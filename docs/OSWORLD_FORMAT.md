# OSWorld-Compatible Format

The `osworld/` directory provides the same five tasks in the OSWorld task JSON
schema and runs them through an **unmodified upstream OSWorld checkout** via the
included adapter.

## Contents

```text
osworld/
├── README.md
├── task_index.json                 # task_id -> JSON / harbor dir / solution / image / UUID
├── task_images.json                # task_id -> Docker image + task dir + category
├── adapter/
│   ├── install.py                  # registers provider/getter/metric with official desktop_env
│   ├── provider.py                 # Docker provider (start/stop/reset/artifact collection)
│   ├── server.py                   # localhost HTTP bridge for the official PythonController
│   ├── getter.py                   # artifact-bundle getter
│   ├── metric.py                   # osw_task_verifier metric (runs the task's verify.py)
│   └── run_task.py                 # DesktopEnv reset/step/evaluate runner
└── evaluation_examples/
    ├── test_all.json / test_small.json   # flat UUID lists (5 tasks)
    └── examples/<category>/task_0X.json  # OSWorld task JSONs
```

Each task JSON follows the standard OSWorld fields: `id`, `snapshot`,
`instruction`, `source`, `config`, `trajectory`, `related_apps`, `evaluator`
(`func = "osw_task_verifier"`, `result.type = "osw_artifact_bundle"`,
`options.task_id/task_dir`), `proxy`, `fixed_ip`,
`possibility_of_env_change`. The `trajectory` field points to the matching
`trajectories/task_0X` directory; see [`TRAJECTORY_FORMAT.md`](TRAJECTORY_FORMAT.md).

## Requirements

1. Unmodified OSWorld checkout at tested commit
   `824274da89357f35f0be3d2dcb5c1f568c0ebf80`:

   ```bash
   git clone https://github.com/xlang-ai/OSWorld.git
   cd OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80
   ```

2. OSWorld Python dependencies in a virtual environment (the official
   `desktop_env` imports). Typical packages: `pydrive gymnasium requests pillow
   numpy pandas lxml cssselect xmltodict openpyxl python-docx python-pptx pypdf
   PyPDF2 rapidfuzz PyYAML filelock toml openai anthropic websocket-client
   chardet pytesseract pyautogui PyGetWindow pdfplumber borb odfpy formulas
   scikit-image ImageHash playwright python-dotenv pytz opencv-python-headless
   librosa fastdtw mutagen scipy`. Only the modules imported by
   `desktop_env.desktop_env` are required for `run_task.py`; the adapter itself
   uses only the standard library.
3. Task images built or loaded (see [`HARBOR_FORMAT.md`](HARBOR_FORMAT.md)).
4. Python ≥ 3.11 on the host.

## Run

From the repository root:

```bash
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
```

`--mode nop` runs the initial state without solving. `--task` accepts
`task_01`, `task_02`, `task_03`, `task_04`, or `task_05`.

Outputs in `--out`:

- `result.json` — task id, UUID, mode, status, reward, verifier summary, checks, OSWorld commit.
- `verifier/reward.json`, `verifier/checks.json`, `verifier/verifier_stdout.txt`.
- `screenshot.png` from `DesktopEnv.reset`.
- `oracle_execution.json` (oracle mode).

## Security modes

The adapter's local HTTP bridge has two explicit modes:

| Mode | Default | Model action space | Notes |
|---|---|---|---|
| **strict** | yes | `/execute` accepts only JSON `["python","-c",<code>]` or `/run_python`; runs as `oai` under `desktop_guard.py osworld-controller` with isolated Python startup (`-I -S -B`) and the PyAutoGUI shim. | Bash, shell commands, and non-Python commands are rejected with HTTP 403 (`policy_denied`). This is the GUI-only-compatible boundary. |
| **compat_bash** | set `OSWORLD_ADAPTER_ALLOW_BASH=1` | Official `/run_bash_script`, `shell=true`, and arbitrary commands run as `oai` in the task container. | Required by official bash-capable OSWorld agents; **not GUI-only**. Do not mix results with strict-mode GUI-only evaluation. |

`/health` reports the active `security_mode`. Oracle solutions are executed
through a host-side trusted provider method (`run_trusted_bash`) and are never
exposed as an HTTP route reachable from model actions.

## Adapter installation

If you have your own OSWorld runner, install the adapter hooks before creating
`DesktopEnv`:

```python
import sys
sys.path.insert(0, "<repo>/osworld")
from adapter.install import install
install()
```

`install()` registers `osw_task_verifier` (metric), `get_osw_artifact_bundle`
(getter), and a `docker` provider backed by the delivered Docker task images.

## Compatibility notes and limitations

- **Docker provider, not VM/QEMU.** The task JSON `snapshot` fields are legacy
  metadata; reset starts a fresh Docker container from the task image. No VM
  snapshot is required or delivered.
- **Stock `run.py` layout.** `test_all.json` / `test_small.json` are flat UUID
  lists and task files are named `task_0X.json`; stock upstream `run.py`
  expects its own domain→UUID layout. Use the delivered adapter runner (or
  `install()`) rather than pointing stock `run.py` at this directory.
- **Strict mode is Python-pyautogui-only.** Official agents that call
  `run_bash_script` require `OSWORLD_ADAPTER_ALLOW_BASH=1` (not GUI-only).
- **PyAutoGUI shim.** `harbor/common/pyautogui.py` (mounted at
  `/opt/osworld_shim/pyautogui.py`) implements mouse, keyboard, drag, scroll,
  screenshot, and `locate*` APIs. `locate*` performs exact template matching
  with Pillow; approximate confidence matching is not implemented.
- **Harmless harness warning.** Under strict mode the official harness may log
  `Could not verify that X11 key auto-repeat is disabled.` because guarded
  Python cannot exec `gsettings`/`xset`. Task status and rewards are
  unaffected.
- **Architecture.** Verified on `linux/arm64`; native `x86_64` guarded runtime
  is NOT CERTIFIED.
