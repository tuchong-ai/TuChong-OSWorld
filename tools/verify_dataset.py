#!/usr/bin/env python3
"""
verify_dataset.py — Tuchong-OSWorld public release integrity verification.

Usage:
    python3 tools/verify_dataset.py [repo_root]

When repo_root is not specified, defaults to the parent of the script's directory.

Checks:
  1. bundle.json is valid and internally consistent
  2. INDEX.jsonl entry count, required fields, unique task IDs / UUIDs
  3. Harbor task directories contain all required task-format files
  4. task.toml metadata matches INDEX.jsonl (name, version, category, difficulty)
  5. Harbor instruction, OSWorld task JSON instruction and UUIDs are consistent
  6. OSWorld task index, image map and task UUID lists cover exactly the tasks
  7. dataset.toml task names and tree digests match harbor/tasks/<dir>
  8. Aggregate counts (tasks, categories, verifier checks) match computed values
  9. images/images.jsonl lists the base image and every per-task image
 10. Trajectory dataset: manifest counts, per-task links, JSON validity, screenshot paths
 11. Recorded-run dataset: manifest counts, videos, trajectories, alignment, summaries, hashes
 12. No local-path / cache / credential residue in dataset files
 13. CHECKSUMS.sha256 covers all data payload files and verifies correctly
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
    "trajectory_dir",
    "success_trajectories",
    "failure_trajectories",
    "total_trajectories",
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
    "task_02_incident_postmortem": [],
    "task_03_order_exceptions": [
        "environment/app.py",
        "environment/browser-policy.json",
        "environment/chromium-wrapper.sh",
    ],
    "task_04_workshop_scheduling": [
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
    print(f"\n=== Verifying Tuchong-OSWorld public release: {repo} ===\n")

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
    task_version = bundle.get("task_version", bundle.get("version"))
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
        all_ok &= check(f"{tid}: task.toml version == bundle task_version", task_sec.get("version") == task_version, f"{task_sec.get('version')} vs {task_version}")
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
            all_ok &= check(
                f"{tid}: OSWorld trajectory path matches trajectory_dir",
                osw_json.get("trajectory") == e.get("trajectory_dir"),
                f"{osw_json.get('trajectory')} vs {e.get('trajectory_dir')}",
            )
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
        "osworld task UUID lists cover exactly the five tasks",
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

    # --- 10. trajectory dataset ---
    traj_root = repo / "trajectories"
    traj_manifest_path = traj_root / "MANIFEST.json"
    traj_manifest = safe_read_json(traj_manifest_path) if traj_manifest_path.is_file() else None
    if traj_manifest is None:
        all_ok &= check("trajectories/MANIFEST.json exists and is valid JSON", False)
    else:
        all_ok &= check("trajectories/MANIFEST.json exists and is valid JSON", True)
        succ_runs = traj_manifest.get("success_runs", [])
        fail_runs = traj_manifest.get("failed_runs", [])
        counts = traj_manifest.get("counts", {})
        task_summary = traj_manifest.get("task_summary", {})
        traj_ids = {e["task_id"] for e in entries}
        all_ok &= check(
            "trajectories: counts match success_runs/failed_runs",
            counts.get("success_trajectories") == len(succ_runs)
            and counts.get("failure_trajectories") == len(fail_runs)
            and counts.get("total_trajectories") == len(succ_runs) + len(fail_runs)
            and counts.get("tasks") == declared_count,
            f"counts={counts} success={len(succ_runs)} failure={len(fail_runs)}",
        )
        all_ok &= check(
            "trajectories: task_summary covers exactly INDEX task IDs",
            set(task_summary) == traj_ids,
            f"{sorted(task_summary)} vs {sorted(traj_ids)}",
        )
        all_ok &= check(
            "trajectories: README and format documentation exist",
            (traj_root / "README.md").is_file() and (repo / "docs" / "TRAJECTORY_FORMAT.md").is_file(),
        )
        all_ok &= check(
            "trajectories: no debug.json dumps packaged",
            not list(traj_root.rglob("debug.json")),
        )
        actual_traj_files = {
            p.relative_to(traj_root).as_posix()
            for p in traj_root.rglob("*")
            if p.is_file() and p.name != "MANIFEST.json"
        }
        manifest_traj_files = {f.get("path") for f in traj_manifest.get("files", []) if isinstance(f, dict)}
        all_ok &= check(
            "trajectories: MANIFEST file list covers actual files",
            actual_traj_files == manifest_traj_files
            and traj_manifest.get("file_count") == len(manifest_traj_files),
            f"actual={len(actual_traj_files)} manifest={len(manifest_traj_files)}",
        )

        traj_manifest_sets = {"success": [], "failure": []}
        trajectory_issues: list[str] = []
        screenshot_refs = 0
        checked_trajectories = 0
        for kind, runs in (("success", succ_runs), ("failure", fail_runs)):
            for run in runs:
                tid = run.get("task_id")
                path = run.get("path")
                if not tid or not path:
                    trajectory_issues.append(f"{kind}: missing task_id/path")
                    continue
                traj_manifest_sets[kind].append(tid)
                expected_prefix = f"{tid}/{'success' if kind == 'success' else 'failed'}/" if kind == "failure" else f"{tid}/success"
                if kind == "success":
                    path_ok = path == expected_prefix
                else:
                    path_ok = path.startswith(expected_prefix) and len(path) > len(expected_prefix)
                if not path_ok:
                    trajectory_issues.append(f"{path}: path layout mismatch")
                    continue
                tdir = traj_root / path
                traj_file = tdir / "trajectory.json"
                summary_file = tdir / "summary.json"
                if not (tdir.is_dir() and traj_file.is_file() and summary_file.is_file()):
                    trajectory_issues.append(f"{path}: missing directory/trajectory.json/summary.json")
                    continue
                traj_data = safe_read_json(traj_file)
                summary = safe_read_json(summary_file)
                if not isinstance(traj_data, dict) or not isinstance(traj_data.get("steps"), list) or not traj_data["steps"]:
                    trajectory_issues.append(f"{path}: invalid trajectory.json")
                    continue
                if not isinstance(summary, dict):
                    trajectory_issues.append(f"{path}: invalid summary.json")
                    continue
                if summary.get("task_id") != tid or summary.get("record_type") != kind:
                    trajectory_issues.append(f"{path}: summary task_id/record_type mismatch")
                if summary.get("trajectory_sha256") != sha256_file(traj_file):
                    trajectory_issues.append(f"{path}: summary trajectory_sha256 mismatch")
                if kind == "success":
                    if not (summary.get("reward") == 1.0 and summary.get("checks_passed") == summary.get("checks_total")):
                        trajectory_issues.append(f"{path}: success entry is not reward=1.0/all checks")
                else:
                    if not (isinstance(summary.get("reward"), (int, float)) and summary["reward"] < 1.0):
                        trajectory_issues.append(f"{path}: failure entry has reward>=1.0")
                    if summary.get("failure_class") != "model_capability" or not summary.get("failure_subtype"):
                        trajectory_issues.append(f"{path}: failure metadata missing")
                if summary.get("checks_passed") != run.get("checks_passed") or summary.get("checks_total") != run.get("checks_total"):
                    trajectory_issues.append(f"{path}: manifest/summary check counts mismatch")
                if summary.get("trajectory_steps") != len(traj_data.get("steps", [])) or summary.get("trajectory_steps") != run.get("trajectory_steps"):
                    trajectory_issues.append(f"{path}: manifest/summary trajectory step count mismatch")
                shot_files = [p for p in tdir.iterdir() if p.is_file() and p.name.startswith("screenshot_")]
                if summary.get("screenshot_count") != len(shot_files) or run.get("screenshot_count") != len(shot_files):
                    trajectory_issues.append(f"{path}: screenshot_count mismatch ({len(shot_files)})")
                # every referenced image path in the ATIF steps must resolve inside the attempt directory
                for step in traj_data.get("steps", []):
                    for result in (step.get("observation") or {}).get("results", []):
                        content = result.get("content")
                        if not isinstance(content, list):
                            continue
                        for item in content:
                            if isinstance(item, dict) and item.get("type") == "image":
                                src = (item.get("source") or {}).get("path")
                                screenshot_refs += 1
                                if not src or not (tdir / src).is_file():
                                    trajectory_issues.append(f"{path}: missing screenshot {src!r}")
                checked_trajectories += 1
        all_ok &= check(
            f"trajectories: {checked_trajectories} attempt directories valid, JSON parsed, {screenshot_refs} screenshot references resolved",
            not trajectory_issues,
            f"issues={trajectory_issues[:5]}" if trajectory_issues else "",
        )
        for e in entries:
            tid = e["task_id"]
            ts = task_summary.get(tid, {})
            succ_n = sum(1 for r in succ_runs if r.get("task_id") == tid)
            fail_n = sum(1 for r in fail_runs if r.get("task_id") == tid)
            all_ok &= check(
                f"{tid}: INDEX trajectory counts match manifest",
                e.get("success_trajectories") == succ_n
                and e.get("failure_trajectories") == fail_n
                and e.get("total_trajectories") == succ_n + fail_n
                and ts.get("success_trajectories") == succ_n
                and ts.get("failure_trajectories") == fail_n,
                f"index={e.get('success_trajectories')}/{e.get('failure_trajectories')} manifest={succ_n}/{fail_n}",
            )
            all_ok &= check(
                f"{tid}: trajectory directory exists",
                (repo / e.get("trajectory_dir", "")).is_dir(),
                e.get("trajectory_dir", ""),
            )
        bt = bundle.get("trajectories", {})
        all_ok &= check(
            "bundle.json: trajectory summary matches manifest",
            bt.get("success_trajectories") == len(succ_runs)
            and bt.get("failure_trajectories") == len(fail_runs)
            and bt.get("total_trajectories") == len(succ_runs) + len(fail_runs)
            and bt.get("screenshots") == counts.get("screenshots"),
            f"{bt} vs {counts}",
        )

    # --- 10b. recorded-run dataset ---
    rec_root = repo / "recordings"
    rec_manifest_path = rec_root / "MANIFEST.json"
    rec_manifest = safe_read_json(rec_manifest_path) if rec_manifest_path.is_file() else None
    if rec_manifest is None:
        all_ok &= check("recordings/MANIFEST.json exists and is valid JSON", False)
    else:
        all_ok &= check("recordings/MANIFEST.json exists and is valid JSON", True)
        rec_tasks = rec_manifest.get("task_summary", {})
        rec_counts = rec_manifest.get("counts", {})
        traj_ids = {e["task_id"] for e in entries}
        all_ok &= check(
            "recordings: README and format documentation exist",
            (rec_root / "README.md").is_file() and (repo / "docs" / "RECORDING_FORMAT.md").is_file(),
        )
        all_ok &= check(
            "recordings: no debug.json dumps packaged",
            not list(rec_root.rglob("debug.json")),
        )
        all_ok &= check(
            "recordings: task_summary covers exactly INDEX task IDs",
            set(rec_tasks) == traj_ids,
            f"{sorted(rec_tasks)} vs {sorted(traj_ids)}",
        )
        all_ok &= check(
            "recordings: counts match task_summary",
            rec_counts.get("tasks") == len(rec_tasks)
            and rec_counts.get("videos") == len(rec_tasks)
            and rec_counts.get("success", 0) + rec_counts.get("completed_trial", 0) == len(rec_tasks),
            f"counts={rec_counts}",
        )
        actual_rec_files = {
            p.relative_to(rec_root).as_posix()
            for p in rec_root.rglob("*")
            if p.is_file() and p.name != "MANIFEST.json"
        }
        manifest_rec_files = {f.get("path"): f for f in rec_manifest.get("files", []) if isinstance(f, dict)}
        all_ok &= check(
            "recordings: MANIFEST file list covers actual files",
            actual_rec_files == set(manifest_rec_files) and rec_manifest.get("file_count") == len(manifest_rec_files),
            f"actual={len(actual_rec_files)} manifest={len(manifest_rec_files)}",
        )
        rec_issues: list[str] = []
        rec_screenshot_refs = 0
        for e in entries:
            tid = e["task_id"]
            meta = rec_tasks.get(tid) or {}
            path = meta.get("path")
            if path != tid:
                rec_issues.append(f"{tid}: manifest path mismatch ({path!r})")
                continue
            tdir = rec_root / path
            required = [
                "README.md", "recording.mp4", "trajectory.json", "alignment.json",
                "alignment_verification.json", "summary.json", "recording_metadata.json",
                "verifier/reward.json", "verifier/checks.json",
            ]
            missing = [name for name in required if not (tdir / name).is_file()]
            if missing:
                rec_issues.append(f"{tid}: missing {missing}")
                continue
            traj = safe_read_json(tdir / "trajectory.json")
            summary = safe_read_json(tdir / "summary.json")
            align = safe_read_json(tdir / "alignment.json")
            averif = safe_read_json(tdir / "alignment_verification.json")
            if not isinstance(traj, dict) or not isinstance(traj.get("steps"), list) or not traj["steps"]:
                rec_issues.append(f"{tid}: invalid trajectory.json")
                continue
            if not isinstance(summary, dict) or not isinstance(summary.get("run"), dict):
                rec_issues.append(f"{tid}: invalid summary.json")
                continue
            if not isinstance(align, dict) or not isinstance(align.get("steps"), list):
                rec_issues.append(f"{tid}: invalid alignment.json")
                continue
            if not isinstance(averif, dict) or "mean_corr_at_claimed_time" not in averif:
                rec_issues.append(f"{tid}: invalid alignment_verification.json")
                continue
            run = summary["run"]
            if summary.get("task_id") != tid or run.get("reward_valid") is not True:
                rec_issues.append(f"{tid}: summary task_id/reward_valid mismatch")
            if meta.get("reward") != run.get("reward") or meta.get("checks_passed") != run.get("checks_passed") or meta.get("checks_total") != run.get("checks_total"):
                rec_issues.append(f"{tid}: manifest/summary reward/check mismatch")
            if e.get("verifier_checks") != run.get("checks_total"):
                rec_issues.append(f"{tid}: checks_total {run.get('checks_total')} != task verifier_checks {e.get('verifier_checks')}")
            if meta.get("record_type") == "success":
                if not (run.get("reward") == 1.0 and run.get("checks_passed") == run.get("checks_total")):
                    rec_issues.append(f"{tid}: success record is not reward=1.0/all checks")
            elif meta.get("record_type") != "completed_trial":
                rec_issues.append(f"{tid}: unknown record_type {meta.get('record_type')!r}")
            traj_path = tdir / "trajectory.json"
            if meta.get("trajectory_sha256") != sha256_file(traj_path) or summary.get("files", {}).get("trajectory_sha256") != sha256_file(traj_path):
                rec_issues.append(f"{tid}: trajectory_sha256 mismatch")
            if run.get("trajectory_steps") != len(traj["steps"]) or meta.get("trajectory_steps") != len(traj["steps"]):
                rec_issues.append(f"{tid}: trajectory step count mismatch")
            if len(align["steps"]) != len(traj["steps"]):
                rec_issues.append(f"{tid}: alignment step count {len(align['steps'])} != trajectory {len(traj['steps'])}")
            shot_files = [p for p in tdir.iterdir() if p.is_file() and p.name.startswith("screenshot_")]
            if run.get("screenshot_count") != len(shot_files) or meta.get("screenshot_count") != len(shot_files):
                rec_issues.append(f"{tid}: screenshot_count mismatch ({len(shot_files)})")
            for step in traj["steps"]:
                for result in (step.get("observation") or {}).get("results", []):
                    content = result.get("content")
                    if not isinstance(content, list):
                        continue
                    for item in content:
                        if isinstance(item, dict) and item.get("type") == "image":
                            src = (item.get("source") or {}).get("path")
                            rec_screenshot_refs += 1
                            if not src or not (tdir / src).is_file():
                                rec_issues.append(f"{tid}: missing screenshot {src!r}")
            video = meta.get("video") or {}
            vfile = tdir / "recording.mp4"
            if video.get("sha256") != sha256_file(vfile) or video.get("size_bytes") != vfile.stat().st_size:
                rec_issues.append(f"{tid}: recording.mp4 hash/size mismatch")
            if summary.get("video", {}).get("sha256") != video.get("sha256"):
                rec_issues.append(f"{tid}: summary/manifest video sha256 mismatch")
            cov = video.get("coverage") or {}
            if not (cov.get("final_frame_matches_last_screenshot") and cov.get("video_covers_trajectory")):
                rec_issues.append(f"{tid}: video coverage flags not satisfied")
            anchor = align.get("clock_anchor") or {}
            if not (anchor.get("video_starts_before_trajectory") and anchor.get("video_ends_after_trajectory")):
                # final-frame equivalence can cover the short fragment-boundary tail
                if not cov.get("final_frame_matches_last_screenshot"):
                    rec_issues.append(f"{tid}: recording does not cover trajectory bounds")
            if not isinstance(align.get("key_actions"), list) or not align["key_actions"]:
                rec_issues.append(f"{tid}: missing/empty key_actions")
        all_ok &= check(
            f"recordings: 5 task directories valid, trajectories parsed, {rec_screenshot_refs} screenshot references resolved, alignment/JSON/video hashes checked",
            not rec_issues,
            f"issues={rec_issues[:5]}" if rec_issues else "",
        )
        # verify every manifest file hash
        rec_hash_issues = []
        for rel, fmeta in manifest_rec_files.items():
            fp = rec_root / rel
            if not fp.is_file():
                rec_hash_issues.append(f"{rel}: missing")
                continue
            if fmeta.get("sha256") != sha256_file(fp) or fmeta.get("size_bytes") != fp.stat().st_size:
                rec_hash_issues.append(f"{rel}: hash/size mismatch")
        all_ok &= check(
            f"recordings: MANIFEST per-file hashes verified ({len(manifest_rec_files)} files)",
            not rec_hash_issues,
            f"issues={rec_hash_issues[:5]}" if rec_hash_issues else "",
        )
        for e in entries:
            tid = e["task_id"]
            if e.get("recording_video") != f"recordings/{tid}/recording.mp4":
                all_ok &= check(
                    f"{tid}: INDEX recording_video matches manifest layout",
                    False, f"{e.get('recording_video')!r}",
                )
            elif not (repo / e["recording_video"]).is_file():
                all_ok &= check(f"{tid}: INDEX recording_video exists", False)
        br = bundle.get("recordings", {})
        all_ok &= check(
            "bundle.json: recordings summary matches manifest counts",
            br.get("success_runs") == rec_counts.get("success")
            and br.get("total_runs") == rec_counts.get("tasks")
            and br.get("total_video_duration_seconds") == rec_counts.get("total_video_duration_seconds"),
            f"{br} vs {rec_counts}",
        )

    # --- 11. residue scan ---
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
