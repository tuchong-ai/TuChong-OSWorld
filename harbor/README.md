# Harbor-Native Package (Public Release, v3.1.0)

This directory contains the Harbor-native form of all five public tasks.

## Contents

```text
harbor/
├── build.sh                 # Build base + five task images from source
├── dataset.toml             # Dataset manifest with task tree digests
├── common/                  # Shared guarded desktop base (Dockerfile, guard, profiles, shim, archive helper)
└── tasks/
    ├── task_01_vendor_reconciliation/   # LibreOffice Calc, L3, 87 checks
    ├── task_02_incident_postmortem/      # LibreOffice Writer, L3, 70 checks
    ├── task_03_order_exceptions/        # Chromium + HarborOps ERP, L4, 48 checks
    ├── task_04_workshop_scheduling/     # Chromium + ScheduleHub, L4, 26 checks
    └── task_05_inbox_triage/            # Desktop GUI apps, L3, 21 checks
```

Each task directory contains `task.toml`, `instruction.md`, `task_spec.md`,
`README.md`, `environment/`, `solution/`, and `tests/`.

## Quick start

```bash
cd harbor
bash build.sh        # or: docker load the Release arm64 image archive

# From the repository root:
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
```

Expected: Oracle `reward = 1.0` with all checks passed; NOP `reward = 0.0`.

## Images

- `osworld-v3-base:1.0.0` — shared base (`common/Dockerfile`)
- `osw-v3-task_01:latest` — task 01
- `osw-v3-task_02:latest` — task 02
- `osw-v3-task_03:latest` — task 03
- `osw-v3-task_04:latest` — task 04
- `osw-v3-task_05:latest` — task 05

Task verifiers run in a separate container built from each task's
`tests/Dockerfile` (pinned `python:3.12-slim` digest + pinned packages).

Detailed format, artifacts, and guard description:
[`../docs/HARBOR_FORMAT.md`](../docs/HARBOR_FORMAT.md) and
[`../docs/TASK_FORMAT.md`](../docs/TASK_FORMAT.md).
