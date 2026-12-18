"""Official OSWorld metric bridge to the task verifier."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

DELIVERY_ROOT = Path(os.environ.get("OSW_ROOT") or os.environ.get("OSW_V2_ROOT") or Path(__file__).resolve().parents[2])


def _safe_extract(bundle: bytes, target: Path) -> None:
    if not bundle:
        return
    with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as tf:
        for member in tf.getmembers():
            name = member.name.lstrip("./")
            if not name or name.startswith("/") or ".." in Path(name).parts:
                continue
            if not (member.isfile() or member.isdir()):
                continue
            dest = target / name
            if member.isdir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is not None:
                    with open(dest, "wb") as out:
                        shutil.copyfileobj(src, out)


def osw_task_verifier(result_state, task_id=None, task_dir=None, **kwargs):
    """Metric(result, **options) using the delivered fixed-checklist verifier."""
    if task_dir is None:
        raise ValueError("task_dir option is required")
    task_path = (DELIVERY_ROOT / task_dir).resolve()
    verify_py = task_path / "tests" / "verify.py"
    if not verify_py.is_file():
        print(f"osw_task_verifier: missing verifier {verify_py}", file=sys.stderr)
        return 0.0

    out_dir = Path(os.environ.get("OSW_RESULT_DIR", tempfile.mkdtemp(prefix="osw-verifier-")))
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="osw-artifacts-") as td:
        art_root = Path(td)
        try:
            _safe_extract(result_state if isinstance(result_state, (bytes, bytearray)) else b"", art_root)
        except Exception as exc:  # noqa: BLE001
            (out_dir / "checks.json").write_text(
                json.dumps({"reward": 0.0, "error": f"artifact bundle error: {exc}"}, indent=2),
                encoding="utf-8",
            )
            (out_dir / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
            return 0.0

        env = dict(os.environ)
        env["ARTIFACT_ROOT"] = str(art_root)
        env["VERIFIER_DIR"] = str(out_dir)
        proc = subprocess.run(
            [sys.executable, str(verify_py)],
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
        )
        (out_dir / "verifier_stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
        (out_dir / "verifier_stderr.txt").write_text(proc.stderr or "", encoding="utf-8")
        reward_file = out_dir / "reward.json"
        try:
            reward = float(json.loads(reward_file.read_text(encoding="utf-8"))["reward"])
        except Exception:
            reward = 0.0
            reward_file.write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        print(f"osw_task_verifier[{task_id}]: reward={reward} checks_json={(out_dir / 'checks.json').is_file()}")
        return 1.0 if reward >= 1.0 else 0.0
