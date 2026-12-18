#!/usr/bin/env python3
"""
verify_dataset.py — Tuchong-OSWorld public demo integrity verification.

Usage:
    python3 tools/verify_dataset.py [repo_root]

When repo_root is not specified, defaults to the parent of the script's directory.

Checks:
  1. bundle.json is valid and internally consistent
  2. INDEX.jsonl entry count, required fields, unique task IDs / UUIDs
  3. Harbor task directories contain all required task-format files
  4. task.toml metadata matches INDEX.jsonl (name, version, category, difficulty)
  5. Harbor instruction, OSWorld task JSON instruction and UUIDs are consistent
  6. OSWorld task index, image map and task UUID lists cover exactly the demo tasks
  7. dataset.toml task names and tree digests match harbor/tasks/<dir>
  8. Aggregate counts (tasks, categories, verifier checks) match computed values
  9. images/images.jsonl lists the base image and every per-task image
 10. No local-path / cache / credential residue in dataset files
 11. CHECKSUMS.sha256 covers all data payload files and verifies correctly
     (Release-hosted image archive not yet downloaded is reported as skipped)

Exit status is 0 only when all checks pass.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None

REQUIRED_INDEX_FIELDS = [
    "task_id",
    "harbor_task_id",
    "harbor_task_name",
    "osworld_uuid",
    "task_name",
    "category",
    "difficulty",
    "task_type",
    "instruction_sha256",
    "osworld_instruction_sha256",
    "environment_sha256",
    "evaluator_sha256",
    "expected_sha256",
    "tests_tree_sha256",
    "harbor_dir",
    "osworld_json",
    "docker_image",
    "verifier_checks",
    "verifier_goal_checks",
    "estimated_actions",
    "solution",
    "oracle_reward",
    "nop_reward",
]

COMMON_REQUIRED_FILES = [
    "task.toml",
    "instruction.md",
    "task_spec.md",
    "README.md",
    "environment/Dockerfile",
    "environment/entrypoint.sh",
    "environment/init_state.py",
    "solution/solve.sh",
    "tests/verify.py",
    "tests/test.sh",
    "tests/expected.json",
    "tests/Dockerfile",
]

# Task-specific environment payloads that the Dockerfiles COPY.
TASK_EXTRA_FILES = {
    "task_01_vendor_reconciliation": [],
    "task_03_order_exceptions": [
        "environment/app.py",
        "environment/browser-policy.json",
        "environment/chromium-wrapper.sh",
    ],
    "task_05_inbox_triage": [
        "tests/golden/a_invoice_scan.pdf",
        "tests/golden/invoice_draft.pdf",
        "tests/golden/notes_client_call.txt",
        "tests/golden/q4_metrics.md",
        "tests/golden/scan_contract.pdf",
        "tests/golden/vendor_quote.txt",
        "tests/golden/warehouse_door.jpg",
        "tests/golden/whiteboard_photo.png",
    ],
}

# Repository metadata excluded from CHECKSUMS coverage (same convention as
# the dataset manifest: infra/docs metadata rather than data payload).
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".git", "node_modules", "assets"}
EXCLUDE_FILES = {
    "CHECKSUMS.sha256",
    "README.md",
    "README.zh-CN.md",
    "LICENSE",
    ".gitignore",
    "CITATION.cff",
}
RELEASE_ASSET_PREFIX = "images/"

FORBIDDEN_PATTERNS = [
    ("local_user_path", re.compile("/" + "Users/[A-Za-z0-9._-]+")),
    ("mac_temp_path", re.compile("/" + "var/folders/")),
    ("private_key", re.compile("BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("python_cache", re.compile("__pycache__|\\.pyc\\b")),
]
TEXT_EXTS = {
    ".md", ".txt", ".json", ".jsonl", ".toml", ".py", ".sh", ".c", ".json",
    ".yaml", ".yml", ".cfg", ".ini", ".csv", ".cff",
}
TEXT_NAMES = {"Dockerfile", "LICENSE", "NOTICE", ".gitignore", "build.sh"}


def check(name: str, ok: bool, detail: str = "") -> bool:
    status = "PASS" if ok else "FAIL"
    msg = f"  [{status}] {name}"
    if detail:
        msg += f": {detail}"
    print(msg)
    return ok


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def safe_read_json(path: Path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def safe_read_jsonl(path: Path) -> list[dict] | None:
    try:
        out = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out
    except (json.JSONDecodeError, OSError):
        return None


def tree_digest(base: Path) -> str:
    """sha256 over sorted (relative_path + NUL + file_sha256 + LF) entries."""
    items = []
    for p in sorted(x for x in base.rglob("*") if x.is_file()):
        rel = p.relative_to(base).as_posix()
        items.append(f"{rel}\0{sha256_file(p)}\n")
    return sha256_bytes("".join(items).encode("utf-8"))


def verify(repo: Path) -> bool:
    all_ok = True
    print(f"\n=== Verifying Tuchong-OSWorld demo bundle: {repo} ===\n")

    if tomllib is None:
        print("  [FAIL] Python >= 3.11 is required (tomllib unavailable)")
        return False

    # --- 1. bundle.json ---
    bundle_path = repo / "bundle.json"
    bundle = safe_read_json(bundle_path) if bundle_path.exists() else None
    if bundle is None:
        return check("bundle.json exists and is valid JSON", False)
    declared_count = bundle.get("task_count", 0)
    selected = bundle.get("selected_task_ids", [])
    all_ok &= check(
        "bundle.json: task_count == len(selected_task_ids)",
        declared_count == len(selected),
        f"{declared_count} vs {len(selected)}",
    )

    # --- 2. INDEX.jsonl ---
    index_path = repo / "INDEX.jsonl"
    entries = safe_read_jsonl(index_path) if index_path.exists() else None
    if entries is None:
        all_ok &= check("INDEX.jsonl: valid JSONL", False, "parse error or missing")
        entries = []
    else:
        all_ok &= check("INDEX.jsonl: valid JSONL", True)
    all_ok &= check(
        "INDEX.jsonl count == bundle.task_count",
        len(entries) == declared_count,
        f"{len(entries)} vs {declared_count}",
    )
    ids = [e.get("task_id") for e in entries]
    uuids = [e.get("osworld_uuid") for e in entries]
    all_ok &= check("INDEX.jsonl: task_id values unique", len(set(ids)) == len(ids))
    all_ok &= check("INDEX.jsonl: osworld_uuid values unique", len(set(uuids)) == len(uuids))
    all_ok &= check(
        "INDEX.jsonl: task_id set == bundle.selected_task_ids",
        set(ids) == set(selected),
        f"index={sorted(ids)} bundle={sorted(selected)}",
    )
    for e in entries:
        missing = [f for f in REQUIRED_INDEX_FIELDS if f not in e]
        all_ok &= check(
            f"{e.get('task_id', '?')}: INDEX has all required fields",
            not missing,
            f"missing={missing}" if missing else "",
        )

    # --- 3/4/5/6. per-task Harbor + OSWorld consistency ---
    osw_index_path = repo / "osworld" / "task_index.json"
    osw_images_path = repo / "osworld" / "task_images.json"
    osw_index = safe_read_json(osw_index_path) or []
    osw_images = safe_read_json(osw_images_path) or {}
    osw_by_id = {x.get("task_id"): x for x in osw_index}
    harbor_dir = repo / "harbor" / "tasks"

    actual_task_dirs = sorted(d.name for d in harbor_dir.iterdir() if d.is_dir()) if harbor_dir.is_dir() else []
    expected_dirs = sorted(e["harbor_task_id"] for e in entries)
    all_ok &= check(
        "harbor/tasks/ directory set == INDEX harbor_task_id set",
        actual_task_dirs == expected_dirs,
        f"{actual_task_dirs} vs {expected_dirs}",
    )

    total_checks = 0
    total_goal = 0
    total_actions = 0
    category_counts: dict[str, int] = {}
    difficulty_counts: dict[str, int] = {}
    task_meta: dict[str, dict] = {}

    for e in entries:
        tid = e["task_id"]
        tdir = harbor_dir / e["harbor_task_id"]
        required = COMMON_REQUIRED_FILES + TASK_EXTRA_FILES.get(e["harbor_task_id"], [])
        missing = [f for f in required if not (tdir / f).is_file()]
        all_ok &= check(
            f"{tid}: required Harbor task files present ({len(required)})",
            not missing,
            f"missing={missing}" if missing else "",
        )

        toml_path = tdir / "task.toml"
        cfg = tomllib.loads(toml_path.read_text(encoding="utf-8")) if toml_path.is_file() else {}
        task_sec = cfg.get("task", {})
        meta = cfg.get("metadata", {})
        env_sec = cfg.get("environment", {})
        all_ok &= check(f"{tid}: task.toml name matches INDEX", task_sec.get("name") == e.get("harbor_task_name"), f"{task_sec.get('name')} vs {e.get('harbor_task_name')}")
        all_ok &= check(f"{tid}: task.toml version == bundle version", task_sec.get("version") == bundle.get("version"), f"{task_sec.get('version')} vs {bundle.get('version')}")
        all_ok &= check(f"{tid}: task.toml category matches INDEX", meta.get("category") == e["category"], f"{meta.get('category')} vs {e['category']}")
        all_ok &= check(f"{tid}: task.toml difficulty matches INDEX", meta.get("difficulty") == e["difficulty"], f"{meta.get('difficulty')} vs {e['difficulty']}")
        all_ok &= check(f"{tid}: task.toml docker_image matches INDEX", env_sec.get("docker_image") == e["docker_image"], f"{env_sec.get('docker_image')} vs {e['docker_image']}")
        native_task_meta = meta.get("osworld_native_task", "")
        all_ok &= check(
            f"{tid}: task.toml osworld_native_task exists",
            bool(native_task_meta) and (repo / native_task_meta).is_file(),
            native_task_meta,
        )

        # instruction consistency
        instr_path = tdir / "instruction.md"
        instr_bytes = instr_path.read_bytes() if instr_path.is_file() else b""
        all_ok &= check(
            f"{tid}: instruction.md sha256 matches INDEX",
            sha256_bytes(instr_bytes) == e["instruction_sha256"],
        )
        osw_json_path = repo / e["osworld_json"]
        osw_json = safe_read_json(osw_json_path) if osw_json_path.is_file() else None
        all_ok &= check(f"{tid}: OSWorld task JSON exists and parses", osw_json is not None, e["osworld_json"])
        if osw_json:
            all_ok &= check(f"{tid}: OSWorld JSON id matches INDEX uuid", osw_json.get("id") == e["osworld_uuid"])
            all_ok &= check(
                f"{tid}: OSWorld instruction matches Harbor instruction.md",
                osw_json.get("instruction") == instr_bytes.decode("utf-8").strip(),
            )
            all_ok &= check(
                f"{tid}: OSWorld instruction hash matches INDEX",
                sha256_bytes(osw_json.get("instruction", "").encode("utf-8")) == e["osworld_instruction_sha256"],
            )
            ev = osw_json.get("evaluator", {})
            opts = ev.get("options", {})
            all_ok &= check(f"{tid}: OSWorld evaluator func == osw_task_verifier", ev.get("func") == "osw_task_verifier")
            all_ok &= check(f"{tid}: OSWorld evaluator task_dir matches harbor dir", opts.get("task_dir") == f"harbor/tasks/{e['harbor_task_id']}", str(opts.get("task_dir")))
            all_ok &= check(f"{tid}: OSWorld evaluator task_id matches", opts.get("task_id") == tid, str(opts.get("task_id")))
            ev_paths = ev.get("result", {}).get("paths", [])
            toml_artifacts = [str(x).lstrip("/") for x in cfg.get("artifacts", [])]
            all_ok &= check(
                f"{tid}: OSWorld result paths == task.toml artifacts",
                sorted(ev_paths) == sorted(toml_artifacts),
                f"{sorted(ev_paths)} vs {sorted(toml_artifacts)}" if sorted(ev_paths) != sorted(toml_artifacts) else "",
            )

        # OSWorld index / image map entries
        oi = osw_by_id.get(tid)
        all_ok &= check(f"{tid}: present in osworld/task_index.json", oi is not None)
        if oi:
            all_ok &= check(f"{tid}: task_index task_json matches INDEX", oi.get("task_json") == e["osworld_json"])
            all_ok &= check(f"{tid}: task_index uuid matches INDEX", oi.get("uuid") == e["osworld_uuid"])
            all_ok &= check(f"{tid}: task_index image matches INDEX", oi.get("image") == e["docker_image"])
            all_ok &= check(f"{tid}: task_index task_dir exists", (repo / oi.get("task_dir", "")).is_dir())
            all_ok &= check(f"{tid}: task_index solution exists", (repo / oi.get("solution", "")).is_file())
        img = osw_images.get(tid, {})
        all_ok &= check(f"{tid}: present in osworld/task_images.json", img.get("image") == e["docker_image"])

        # digests: environment/, tests/ and full task tree
        env_digest = tree_digest(tdir / "environment")
        tests_digest = tree_digest(tdir / "tests")
        verify_py = tdir / "tests" / "verify.py"
        expected_json = tdir / "tests" / "expected.json"
        all_ok &= check(f"{tid}: environment tree sha256 matches INDEX", env_digest == e["environment_sha256"])
        all_ok &= check(f"{tid}: verifier sha256 matches INDEX", sha256_file(verify_py) == e["evaluator_sha256"])
        all_ok &= check(f"{tid}: expected.json sha256 matches INDEX", sha256_file(expected_json) == e["expected_sha256"])
        all_ok &= check(f"{tid}: tests tree digest matches INDEX", tests_digest == e["tests_tree_sha256"])

        total_checks += int(e["verifier_checks"])
        total_goal += int(e["verifier_goal_checks"])
        total_actions += int(e["estimated_actions"])
        category_counts[e["category"]] = category_counts.get(e["category"], 0) + 1
        difficulty_counts[e["difficulty"]] = difficulty_counts.get(e["difficulty"], 0) + 1
        task_meta[e["harbor_task_id"]] = {"task_id": tid, "name": task_sec.get("name")}

    all_ok &= check(
        "osworld/task_index.json count == bundle.task_count",
        len(osw_index) == declared_count,
        f"{len(osw_index)} vs {declared_count}",
    )
    all_ok &= check(
        "osworld task UUID lists cover exactly the demo tasks",
        sorted(safe_read_json(repo / "osworld" / "evaluation_examples" / "test_all.json") or []) == sorted(uuids)
        and sorted(safe_read_json(repo / "osworld" / "evaluation_examples" / "test_small.json") or []) == sorted(uuids),
    )
    all_ok &= check(
        "bundle.json: total_verifier_checks matches sum(INDEX)",
        bundle.get("total_verifier_checks") == total_checks,
        f"{bundle.get('total_verifier_checks')} vs {total_checks}",
    )
    all_ok &= check(
        "bundle.json: total_verifier_goal_checks matches sum(INDEX)",
        bundle.get("total_verifier_goal_checks") == total_goal,
        f"{bundle.get('total_verifier_goal_checks')} vs {total_goal}",
    )
    all_ok &= check(
        "bundle.json: estimated_actions_total matches sum(INDEX)",
        bundle.get("estimated_actions_total") == total_actions,
        f"{bundle.get('estimated_actions_total')} vs {total_actions}",
    )
    all_ok &= check(
        "bundle.json: category_counts match INDEX",
        bundle.get("category_counts") == category_counts,
        f"{bundle.get('category_counts')} vs {category_counts}",
    )
    all_ok &= check(
        "bundle.json: difficulty_counts match INDEX",
        bundle.get("difficulty_counts") == difficulty_counts,
        f"{bundle.get('difficulty_counts')} vs {difficulty_counts}",
    )

    # --- 7. dataset.toml digests ---
    dataset_toml = repo / "harbor" / "dataset.toml"
    dt = tomllib.loads(dataset_toml.read_text(encoding="utf-8")) if dataset_toml.is_file() else {}
    ds_tasks = {t.get("name"): t.get("digest") for t in dt.get("tasks", [])}
    for e in entries:
        tdir = harbor_dir / e["harbor_task_id"]
        tname = task_meta[e["harbor_task_id"]]["name"]
        want = "sha256:" + tree_digest(tdir)
        all_ok &= check(
            f"{e['task_id']}: dataset.toml task digest matches task tree",
            ds_tasks.get(tname) == want,
            f"{ds_tasks.get(tname)} vs {want}" if ds_tasks.get(tname) != want else "",
        )
    all_ok &= check(
        "dataset.toml: task count matches bundle",
        len(dt.get("tasks", [])) == declared_count,
        f"{len(dt.get('tasks', []))} vs {declared_count}",
    )

    # --- 9. images manifest ---
    images_jsonl = repo / "images" / "images.jsonl"
    img_rows = safe_read_jsonl(images_jsonl) if images_jsonl.exists() else None
    if img_rows is None:
        all_ok &= check("images/images.jsonl: valid JSONL", False)
        img_rows = []
    else:
        all_ok &= check("images/images.jsonl: valid JSONL", True)
    img_tags = {r.get("tag") for r in img_rows}
    all_ok &= check(
        "images.jsonl lists every task image and the base image",
        {e["docker_image"] for e in entries}.issubset(img_tags) and "osworld-v3-base:1.0.0" in img_tags,
        f"tags={sorted(img_tags)}",
    )
    for e in entries:
        df = harbor_dir / e["harbor_task_id"] / "environment" / "Dockerfile"
        df_text = df.read_text(encoding="utf-8") if df.is_file() else ""
        all_ok &= check(
            f"{e['task_id']}: Dockerfile base image tag corresponds to images.jsonl",
            "ARG BASE_IMAGE=osworld-v3-base:1.0.0" in df_text,
        )

    # --- 10. residue scan ---
    residue_hits: list[str] = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in {".git", "assets", "images"}]
        for fname in files:
            p = Path(root) / fname
            rel = p.relative_to(repo).as_posix()
            if fname in {"verify_dataset.py", ".gitignore"}:
                continue
            if p.suffix.lower() in TEXT_EXTS or fname in TEXT_NAMES:
                txt = safe_read_text(p)
                if txt is None:
                    continue
                for rule, pat in FORBIDDEN_PATTERNS:
                    if pat.search(txt):
                        residue_hits.append(f"{rel}:{rule}")
    all_ok &= check(
        "No local-path, cache or private-key residue in dataset files",
        not residue_hits,
        f"hits={residue_hits[:5]}" if residue_hits else "",
    )

    # --- 11. CHECKSUMS ---
    checksums_path = repo / "CHECKSUMS.sha256"
    if not checksums_path.is_file():
        all_ok &= check("CHECKSUMS.sha256 exists", False)
    else:
        recorded: dict[str, str] = {}
        for line in checksums_path.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split(maxsplit=1)
            if len(parts) == 2:
                recorded[parts[1].strip()] = parts[0].strip()
        all_files = set()
        for root, dirs, files in os.walk(repo):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for fname in files:
                rel = Path(root, fname).relative_to(repo).as_posix()
                if rel in EXCLUDE_FILES:
                    continue
                all_files.add(rel)
        release_assets = set(bundle.get("release_assets", {}).keys())
        uncovered = all_files - set(recorded.keys())
        all_ok &= check("CHECKSUMS covers all payload files", not uncovered,
                        f"{len(uncovered)} uncovered: {sorted(uncovered)[:5]}" if uncovered else "")
        stale = set(recorded.keys()) - all_files - release_assets
        all_ok &= check("CHECKSUMS has no stale entries", not stale,
                        f"{len(stale)} stale: {sorted(stale)[:5]}" if stale else "")
        pending = (set(recorded.keys()) - all_files) & release_assets
        if pending:
            check(f"CHECKSUMS: {len(pending)} Release asset(s) pending download (skipped)", True)
        mismatches = []
        verified = 0
        for rel_path, expected in sorted(recorded.items()):
            full = repo / rel_path
            if not full.is_file():
                if rel_path in release_assets:
                    continue
                mismatches.append(rel_path)
                continue
            if sha256_file(full) != expected:
                mismatches.append(rel_path)
            verified += 1
        all_ok &= check(
            f"CHECKSUMS verification ({verified} files verified, {len(pending)} release asset(s) skipped)",
            not mismatches,
            f"mismatches={mismatches[:5]}" if mismatches else "",
        )

    # --- Summary ---
    print(f"\n{'=' * 52}")
    print(f"Result: {'ALL PASS' if all_ok else 'HAS FAILURES'}")
    print(f"  Tasks:            {len(entries)}")
    print(f"  Categories:       {dict(sorted(category_counts.items()))}")
    print(f"  Difficulty:       {dict(sorted(difficulty_counts.items()))}")
    print(f"  Verifier checks:  {total_checks} ({total_goal} goal)")
    print(f"{'=' * 52}")
    return all_ok


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    sys.exit(0 if verify(root.resolve()) else 1)
