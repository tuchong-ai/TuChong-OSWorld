# Environment Build and Architecture Status

## Image set

| Image | Source | Notes |
|---|---|---|
| `osworld-v3-base:1.0.0` | `harbor/common/Dockerfile` | Debian bookworm-slim pinned digest `e67eeead...`; fixed Debian snapshot `20261215T000000Z`; minimal XFCE session (xfwm4 only), Xvfb, xdotool, wmctrl, scrot, x11-utils, Python 3.11, `python3-pil`, DejaVu fonts; installs the guard, profiles, PyAutoGUI shim, archive dispatcher, native `.tap` helper, and stub browser. |
| `osw-v3-task_01:latest` | `harbor/tasks/task_01_vendor_reconciliation/environment/Dockerfile` | Adds LibreOffice Calc and `python3-openpyxl`; runs `init_state.py` to build the deterministic ledger workbook. |
| `osw-v3-task_02:latest` | `harbor/tasks/task_02_incident_postmortem/environment/Dockerfile` | Adds LibreOffice Writer, Mousepad, and `python3-docx`; runs deterministic incident-review initialization. |
| `osw-v3-task_03:latest` | `harbor/tasks/task_03_order_exceptions/environment/Dockerfile` | Adds Chromium and the local HarborOps stdlib HTTP app; root-only state; browser policy + wrapper. |
| `osw-v3-task_04:latest` | `harbor/tasks/task_04_workshop_scheduling/environment/Dockerfile` | Adds Chromium and the local ScheduleHub stdlib HTTP app; root-only state; browser policy + wrapper. |
| `osw-v3-task_05:latest` | `harbor/tasks/task_05_inbox_triage/environment/Dockerfile` | Adds Thunar, Mousepad, Ristretto, Xpdf, File Roller, thunar-archive-plugin, p7zip/zip/unzip, `python3-reportlab`, `python3-pil`; removes terminal/launcher entries. |

Verifier images are built from each task's `tests/Dockerfile`
(`python:3.12-slim@sha256:5b5fe8...` + pinned PyPI packages).

## Build contract

```bash
cd harbor
bash build.sh
```

The Dockerfiles use:

- a pinned `debian:bookworm-slim` base digest;
- the fixed Debian snapshot `http://snapshot.debian.org/archive/debian/20261215T000000Z`
  and `.../debian-security/...` (with retry loops);
- local build contexts only (`common/`, `environment/`); no host-specific paths;
- deterministic `init_state.py` scripts run at container entrypoint as root.

Network access is required for a from-scratch build (`snapshot.debian.org` and,
when the verifier image is built, `pypi.org`). A prebuilt archive of the six
images (base + five tasks) is published as a GitHub Release asset so the Quick
Start can run offline after `docker load`.

## Verified architecture: linux/arm64

All runtime validation evidence for this release (Harbor Oracle/NOP, OSWorld
DesktopEnv Oracle/NOP, guard security matrix, GUI/PyAutoGUI behavior, verifier
matrix) was produced on a native `linux/arm64` Docker host (Docker Engine
arm64 on Apple Silicon, Harbor 0.27.0, OSWorld commit `824274da...`).

**Native x86_64 guarded runtime is NOT CERTIFIED.** Landlock ABI ≥ 4 behavior,
seccomp `RET_TRACE`, ptrace supervision, GUI stack, and the archive dispatcher
have not been exercised on a native x86_64 kernel. Building an amd64 image or
running component smoke tests under emulation is not equivalent to
certification. Do not claim x86_64 support for the guarded runtime without an
external certification campaign on real x86_64 hardware (kernel ≥ 6.7).

## Prebuilt image archive

Release asset `TuChong-OSWorld-v3.1.0-images-arm64.tar.zst` contains:

- `osworld-v3-base:1.0.0`
- `osw-v3-task_01:latest`
- `osw-v3-task_02:latest`
- `osw-v3-task_03:latest`
- `osw-v3-task_04:latest`
- `osw-v3-task_05:latest`

Load it with:

```bash
zstd -d images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar
```

## Reproducibility caveats

- Debian packages come from a fixed snapshot; the base `debian:bookworm-slim`
  and verifier `python:3.12-slim` images are pinned by digest.
- Python dependencies in verifier images are version-pinned but not hashed;
  pip resolves transitive dependencies at build time.
- Full `--no-cache` cold-build timing is hardware and network dependent.
- See [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md).
