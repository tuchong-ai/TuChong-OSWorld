# Task Format

Every public task is a self-contained directory under
`harbor/tasks/<task_id>_<slug>/` that is executable in Harbor and mapped 1:1 to
an OSWorld task JSON under `osworld/evaluation_examples/examples/<category>/`.

## Directory layout

```text
harbor/tasks/task_01_vendor_reconciliation/
├── task.toml                  # Harbor task configuration + metadata
├── instruction.md             # Exact instruction shown to the agent
├── task_spec.md               # Goal, required outcomes, verifier summary
├── README.md                  # Task-level packaging notes
├── environment/
│   ├── Dockerfile             # Task image built on osworld-v3-base:1.0.0
│   ├── init_state.py          # Deterministic initial desktop/task state (root-run)
│   └── entrypoint.sh          # Starts guarded desktop + task app
│   └── (task-specific app files, e.g. app.py, browser-policy.json)
├── solution/
│   └── solve.sh               # Oracle reference solution (trusted, non-GUI)
└── tests/
    ├── Dockerfile             # Separate verifier image (pinned dependencies)
    ├── test.sh                # Runs verify.py, writes /logs/verifier/reward.json
    ├── verify.py              # Fixed-checklist verifier (reward 1.0 iff all pass)
    ├── expected.json          # Expected facts / golden values
    └── golden/                # Byte-exact golden fixtures where applicable
```

## `task.toml`

Key fields (schema version 1.4):

| Field | Meaning |
|---|---|
| `task.name` | Dataset task name (`tuchong-ai-lab/osw-XX-...`). |
| `task.version` | Dataset version (`3.0.0`). |
| `task.description` | Short human-readable summary. |
| `metadata.category` | OSWorld category (`libreoffice_calc`, `libreoffice_writer`, `chrome`, `os`). |
| `metadata.difficulty` | Rubric-based complexity label (`L3` or `L4`); not multi-model calibrated. |
| `metadata.related_apps` | Applications the agent is expected to use. |
| `metadata.osworld_native_task` | Relative path of the matching OSWorld JSON. |
| `metadata.estimated_actions` | Estimated GUI action count (rubric estimate). |
| `artifacts` | Absolute in-container paths collected for verification. |
| `[verifier]` | Timeout, `environment_mode = "separate"` (verifier runs in a fresh container). |
| `[agent]` | Task user (`oai`), timeout. |
| `[environment]` | Docker image tag, CPU/memory, `network_mode = "no-network"`. |

## Harbor ↔ OSWorld mapping

| Field | Value |
|---|---|
| Instruction | `instruction.md` and the OSWorld JSON `instruction` are identical after stripping trailing whitespace. |
| UUID | `osworld_uuid` in `INDEX.jsonl` equals the OSWorld JSON `id`. |
| Environment | Both formats launch the same Docker image tag (`osw-v3-task_0X:latest`, built from `harbor/tasks/<dir>/environment/Dockerfile`). |
| Verifier | Both run the same `harbor/tasks/<dir>/tests/verify.py` with the same `ARTIFACT_ROOT` layout. |
| Trajectories | OSWorld JSON `trajectory` points to `trajectories/task_0X`; see [`TRAJECTORY_FORMAT.md`](TRAJECTORY_FORMAT.md). |
| Success | `reward == 1.0` iff every fixed check passes. |

`INDEX.jsonl` records instruction, environment-tree, verifier, and
expected-value SHA-256 digests for independent verification.

## Process guard

Task GUIs do not run with unrestricted child-process execution. The shared
base installs `harbor/common/desktop_guard.py`, which applies:

- Landlock filesystem/execute allowlists and TCP connect/bind rules;
- a seccomp `SECCOMP_RET_TRACE` filter plus ptrace supervisor mediating
  `execve`/`execveat` by tracee-view inode resolution (`openat2` with
  `RESOLVE_NO_MAGICLINKS`), denying dynamic-loader execution and
  injection/racing syscalls;
- per-application profiles from `harbor/common/profiles.json`;
- isolated Python startup (`-I -S -B`) for guard/helper/init entry points.

`task_05` uses a native compiled Thunar archive-plugin helper that forwards
validated archive requests over a peer-authenticated Unix socket to a guarded
File Roller dispatcher; the file manager cannot execute `zip`/`unzip`/`mv`/`rm`.

See [`SECURITY_MODEL.md`](SECURITY_MODEL.md) for the trust boundary and
residual limitations.

## Determinism and artifacts

- `environment/init_state.py` is byte-deterministic (fixed zip timestamps,
  fixed document metadata, generated fixtures from code) and runs as root
  before the agent session.
- Oracle solutions (`solution/solve.sh`) are programmatic reference solutions
  used to produce the expected deliverables; they are not click-by-click GUI
  trajectories. Real GUI rollouts are published separately under
  `trajectories/` (see [`TRAJECTORY_FORMAT.md`](TRAJECTORY_FORMAT.md)).
- Verifiers are fail-closed: missing, unreadable, or malformed artifacts
  produce `reward = 0.0`.
