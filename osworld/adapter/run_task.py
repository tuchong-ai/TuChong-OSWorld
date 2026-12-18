#!/usr/bin/env python3
"""Run one Tuchong-OSWorld task through the official OSWorld DesktopEnv harness.

Example:
  OSWORLD_DIR=/path/to/OSWorld PYTHONPATH=osworld \
    python3 osworld/adapter/run_task.py \
    --task task_01 --mode oracle --out runs/osworld_task_01_oracle

The runner imports the unmodified OSWorld checkout, installs the Tuchong-OSWorld provider
(registered as the "docker" provider), calls reset/observation/controller and
evaluate(), and stores the resulting screenshot and verifier evidence.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

DELIVERY_ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="task_01, task_02, task_03, task_04, or task_05")
    ap.add_argument("--mode", choices=["oracle", "nop"], default="oracle")
    ap.add_argument("--out", required=True)
    ap.add_argument("--osworld-dir", default=os.environ.get("OSWORLD_DIR", ""))
    args = ap.parse_args()

    if not args.osworld_dir:
        print("ERROR: pass --osworld-dir or set OSWORLD_DIR", file=sys.stderr)
        return 2
    osworld_dir = Path(args.osworld_dir).expanduser().resolve()
    if not (osworld_dir / "desktop_env").is_dir():
        print(f"ERROR: {osworld_dir} is not an OSWorld checkout", file=sys.stderr)
        return 2

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    verifier_dir = out_dir / "verifier"
    verifier_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(osworld_dir))
    sys.path.insert(0, str(DELIVERY_ROOT / "osworld"))

    os.environ["OSWORLD_RECORDING_UPDATE"] = "off"
    os.environ["OSWORLD_ADAPTER_ALLOW_BASH"] = "0"
    os.environ["OSW_ROOT"] = str(DELIVERY_ROOT)
    os.environ["OSW_TASK_MAP"] = str(DELIVERY_ROOT / "osworld" / "task_images.json")
    os.environ["OSW_RESULT_DIR"] = str(verifier_dir)

    from adapter.install import install

    install()
    from desktop_env.desktop_env import DesktopEnv

    index = {x["task_id"]: x for x in json.loads((DELIVERY_ROOT / "osworld" / "task_index.json").read_text())}
    if args.task not in index:
        print(f"ERROR: unknown task {args.task}", file=sys.stderr)
        return 2
    entry = index[args.task]
    task_json = json.loads((DELIVERY_ROOT / entry["task_json"]).read_text(encoding="utf-8"))

    commit = ""
    try:
        commit = subprocess.check_output(["git", "-C", str(osworld_dir), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        pass

    env = None
    result = {
        "task_id": args.task,
        "task_uuid": task_json["id"],
        "mode": args.mode,
        "osworld_commit": commit,
        "osworld_dir": str(osworld_dir),
        "out_dir": str(out_dir),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    try:
        env = DesktopEnv(
            provider_name="docker",
            region=None,
            path_to_vm=args.task,
            snapshot_name=task_json.get("snapshot", "init_state"),
            action_space="pyautogui",
            screen_size=(1280, 800),
            headless=True,
            require_a11y_tree=False,
            require_terminal=False,
            cache_dir=str(out_dir / "cache"),
        )
        obs = env.reset(task_config=task_json)
        if obs and obs.get("screenshot"):
            (out_dir / "screenshot.png").write_bytes(obs["screenshot"])

        if args.mode == "oracle":
            solve_path = DELIVERY_ROOT / entry["solution"]
            script = solve_path.read_text(encoding="utf-8")
            # Oracle scripts are trusted dataset code; execute them through
            # the local host-side provider method, never through the
            # model-reachable adapter HTTP bash endpoint.
            solve_res = env.provider.run_trusted_bash(script, timeout=300, working_dir="/home/oai")
            (out_dir / "oracle_execution.json").write_text(json.dumps(solve_res, indent=2), encoding="utf-8")
            if not solve_res or solve_res.get("returncode") != 0:
                result["oracle_error"] = solve_res
        env.step("WAIT")
        reward = env.evaluate()
        result["reward"] = float(reward) if reward is not None else 0.0

        reward_f = verifier_dir / "reward.json"
        checks_f = verifier_dir / "checks.json"
        if reward_f.is_file():
            result["verifier_summary"] = json.loads(reward_f.read_text(encoding="utf-8"))
        if checks_f.is_file():
            result["checks"] = json.loads(checks_f.read_text(encoding="utf-8")).get("checks", [])
        result["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        result["status"] = "error"
        result["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        if env is not None:
            try:
                env.close()
            except Exception as exc:  # noqa: BLE001
                result["close_error"] = f"{type(exc).__name__}: {exc}"

    (out_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: result.get(k) for k in ("task_id", "mode", "status", "reward", "error", "osworld_commit")}, indent=2))
    return 0 if result.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
