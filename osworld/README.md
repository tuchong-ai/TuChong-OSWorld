# OSWorld-Compatible Package (Public Release, v3.1.0)

This directory runs all five tasks through an **unmodified official
OSWorld harness** using the included adapter.

## Contents

- `evaluation_examples/examples/<category>/task_0X.json` — official OSWorld task JSONs.
- `evaluation_examples/test_all.json`, `test_small.json` — flat UUID lists for all five tasks.
- `task_images.json` — task ID → Docker image / task directory mapping.
- `task_index.json` — task ID → task JSON, solution, image, UUID, category.
- `adapter/`:
  - `install.py` — registers provider/getter/metric with official `desktop_env`.
  - `provider.py` — Docker provider (start/stop/reset/artifact collection).
  - `server.py` — localhost guest bridge; strict default exposes only guarded Python pyautogui actions, `OSWORLD_ADAPTER_ALLOW_BASH=1` enables non-GUI-only compat bash, trusted Oracle uses a host-side provider method.
  - `getter.py` / `metric.py` — artifact bundle getter and `osw_task_verifier` metric.
  - `run_task.py` — harness runner (`DesktopEnv.reset/step/evaluate`).

## Run

Prerequisites:

1. Official OSWorld checkout at tested commit:

   ```bash
   git clone https://github.com/xlang-ai/OSWorld.git
   cd OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80
   ```

2. OSWorld Python dependencies in your environment (see
   [`../docs/OSWORLD_FORMAT.md`](../docs/OSWORLD_FORMAT.md)).
3. Task images built or loaded (`osworld-v3-base:1.0.0`, `osw-v3-task_01:latest`,
   `osw-v3-task_02:latest`, `osw-v3-task_03:latest`, `osw-v3-task_04:latest`,
   `osw-v3-task_05:latest`).

```bash
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
```

`--mode nop` runs the initial state without solving. Results are written to
`out/result.json`, `out/verifier/checks.json`, `out/verifier/reward.json`, and
`out/screenshot.png`.

## Important boundaries

- **Strict mode (default):** model actions are limited to guarded Python
  `pyautogui` commands. Bash/shell/non-Python requests return HTTP 403.
- **Compat mode (`OSWORLD_ADAPTER_ALLOW_BASH=1`):** enables official
  bash-capable agents; this is **not GUI-only** and must be reported separately.
- **Docker provider, not VM snapshot:** `snapshot` fields are legacy metadata;
  reset starts a fresh container.
- **Stock `run.py`:** not directly compatible with the flat UUID list/task file
  names; use `adapter/run_task.py` or install the adapter.
- **arm64 verified:** native x86_64 guarded runtime is NOT CERTIFIED.

Full documentation: [`../docs/OSWORLD_FORMAT.md`](../docs/OSWORLD_FORMAT.md).
