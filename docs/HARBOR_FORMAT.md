# Harbor Format

The `harbor/` directory is a Harbor-native dataset package: task packages,
shared guarded base, build script, and dataset manifest.

## Requirements

- Docker Engine on `linux/arm64` (the verified architecture; see
  [`ENVIRONMENT_BUILD.md`](ENVIRONMENT_BUILD.md)).
- [Harbor](https://github.com/harbor-framework/harbor) `0.27.0` (tested) or a
  compatible version that supports task schema `1.4` and
  `[verifier] environment_mode = "separate"`.
- Python ≥ 3.11 on the host for `tools/verify_dataset.py`.
- For the fast path: the Release image archive
  `TuChong-OSWorld-v3.1.0-images-arm64.tar.zst` loaded with `docker load`.
- For the source-build path: network access to `snapshot.debian.org` and
  `pypi.org` (verifier images) and a few GB of disk.

## Images

| Tag | Built from | Purpose |
|---|---|---|
| `osworld-v3-base:1.0.0` | `harbor/common/Dockerfile` | Debian bookworm desktop base, minimal XFCE session, guard, profiles, PyAutoGUI shim, archive helper, stub browser. |
| `osw-v3-task_01:latest` | `harbor/tasks/task_01_vendor_reconciliation/environment/Dockerfile` | LibreOffice Calc task image. |
| `osw-v3-task_02:latest` | `harbor/tasks/task_02_incident_postmortem/environment/Dockerfile` | LibreOffice Writer + Mousepad task image. |
| `osw-v3-task_03:latest` | `harbor/tasks/task_03_order_exceptions/environment/Dockerfile` | Chromium + HarborOps local app task image. |
| `osw-v3-task_04:latest` | `harbor/tasks/task_04_workshop_scheduling/environment/Dockerfile` | Chromium + ScheduleHub local app task image. |
| `osw-v3-task_05:latest` | `harbor/tasks/task_05_inbox_triage/environment/Dockerfile` | Desktop GUI (Thunar/Mousepad/Xpdf/Ristretto/File Roller) task image. |

Build from source:

```bash
cd harbor
bash build.sh
```

Harbor's `[environment].docker_image` tags point at these images. If an image
is already present locally, Harbor uses it without rebuilding
(`force_build = false` default). If it is missing, build it with `build.sh`
(or load the Release archive) first.

Each task's verifier (`[verifier] environment_mode = "separate"`) is built
from `tests/Dockerfile` (pinned `python:3.12-slim` digest + pinned pip
packages). That requires either a local copy of the small verifier image or
network access to `pypi.org` the first time a verifier runs.

## Commands

Run from the repository root:

```bash
# Static validation
harbor lint harbor/tasks/task_01_vendor_reconciliation

# Oracle and NOP reference runs (reward 1.0 / 0.0 expected)
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes

harbor run -p harbor/tasks/task_02_incident_postmortem -a oracle --job-name demo_oracle_t02 --yes
harbor run -p harbor/tasks/task_02_incident_postmortem -a nop    --job-name demo_nop_t02    --yes

harbor run -p harbor/tasks/task_03_order_exceptions -a oracle --job-name demo_oracle_t03 --yes
harbor run -p harbor/tasks/task_03_order_exceptions -a nop    --job-name demo_nop_t03    --yes

harbor run -p harbor/tasks/task_04_workshop_scheduling -a oracle --job-name demo_oracle_t04 --yes
harbor run -p harbor/tasks/task_04_workshop_scheduling -a nop    --job-name demo_nop_t04    --yes

harbor run -p harbor/tasks/task_05_inbox_triage -a oracle --job-name demo_oracle_t05 --yes
harbor run -p harbor/tasks/task_05_inbox_triage -a nop    --job-name demo_nop_t05    --yes
```

Job results are written under `jobs/` (or the output directory configured in
your Harbor installation). The job `result.json` contains reward, checks
passed/total, and per-trial artifacts.

## Running an agent

Use Harbor's standard agent adapters, for example:

```bash
harbor run -p harbor/tasks/task_01_vendor_reconciliation \
  -a <your-agent> -m <your-model> --job-name demo_agent_t01 --yes
```

The task image provides the desktop (Xvfb + XFCE) on display `:1` and starts
the required application in the guarded process profile. The agent interacts
through the image's GUI; the verifier runs afterwards in a separate container
against the collected artifacts.

## Dataset manifest

`harbor/dataset.toml` lists all five tasks and a tree digest for each:

```text
digest = sha256( concat over sorted files of (relative_path + "\0" + file_sha256 + "\n") )
```

## What Harbor does not do here

- It does not supply an LLM API key or model. You bring your own agent/model.
- All five public tasks are present; commercial licensing support and custom
  datasets are separate from this repository.
- It does not install the OSWorld harness; for OSWorld runs see
  [`OSWORLD_FORMAT.md`](OSWORLD_FORMAT.md).
