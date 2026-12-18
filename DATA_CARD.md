# Data Card

## Dataset Overview

- **Name:** Tuchong-OSWorld 3.0 — Public Demo (`tuchong-ai-lab/tuchong-osworld-demo-v3`)
- **Scale:** 3 tasks from the acceptance-verified Tuchong-OSWorld 3.0 release.
- **Formats:** Harbor-native task packages (`harbor/`) and OSWorld-compatible task JSONs + adapter (`osworld/`).
- **Categories:** `libreoffice_calc` (1), `chrome` (1, local browser-based ERP app), `os` (1, desktop GUI applications).
- **Applications:** LibreOffice Calc; Chromium with a local HarborOps web app; Thunar, Mousepad, Xpdf, Ristretto, and File Roller.
- **Task types:** spreadsheet reconciliation; browser ERP exception resolution with collateral-invariant preservation and handoff email; desktop inbox triage with duplicate handling, archive creation, and CSV reporting.
- **Environments:** shared Debian bookworm desktop base (`osworld-v3-base:1.0.0`) plus three task images, built from pinned `debian:bookworm-slim` digest and fixed Debian snapshot `20261215T000000Z`. Verified architecture: `linux/arm64`.
- **Verifiers:** fixed-checklist Python verifiers with 156 total checks (87 / 48 / 21), reward 1.0 iff every check passes.
- **Source:** tasks, fixtures, verifiers, guard, and adapter authored by Tuchong AI Lab. Task fixtures are generated from code; no third-party creative content is included.
- **License:** TuChong-OSWorld 3.0 Public Demo Dataset License — free for non-commercial academic research and evaluation, no redistribution, citation required; commercial use requires a written license.
- **Release:** tag `v3.0.0`, 2026-12-18.

## Task Inventory

| Task ID | Task | Category | Difficulty (rubric) | Verifier checks | Est. actions | OSWorld UUID |
|---|---|---|---|---:|---:|---|
| `task_01` | Vendor Ledger Reconciliation | `libreoffice_calc` | L3 | 87 (84 goal / 3 invariant) | 70 | `225cdfa1-318a-5b95-881d-6fac622f0b96` |
| `task_03` | HarborOps Order Exception Resolution | `chrome` | L4 | 48 (25 goal / 23 invariant) | 80 | `7847b4cd-67e2-5919-ae0c-c4b79bbd379b` |
| `task_05` | Inbox Triage and Archive | `os` | L3 | 21 (20 goal / 1 invariant) | 90 | `917728c9-d6f6-53cb-9f3d-77e60376889a` |

Per-task summaries, paths, digests, and Oracle/NOP results are in
`INDEX.jsonl`.

## Public Demo and Full Benchmark Boundary

The full Tuchong-OSWorld 3.0 release contains **5 tasks across 4 application
categories** with **252 fixed verifier checks** (difficulty labels L3 ×3,
L4 ×2). This repository releases **3 of those 5 tasks** as the public demo —
spanning LibreOffice Calc, browser-based ERP, and desktop file-manager
workflows with 156 checks — and retains the remaining tasks, extended
commercial materials, and custom dataset services for commercial licensing.

### Selection criteria

The demo tasks were selected from the acceptance-verified 3.0 final release,
not by directory order:

- clear, externally understandable task goals;
- standalone runnable environments with complete dependencies;
- deterministic, independently validated verifiers;
- reproducible Oracle/NOP results;
- multi-step GUI workflows with real constraint reasoning rather than trivial
  clicks;
- distinct application families and operation scenarios;
- no known security, copyright, or data-leak issue.

No task was simplified or weakened for the public demo: instructions,
verifiers, expected values, golden fixtures, and scoring logic are the same as
in the accepted 3.0 release.

## Evaluation Protocol Boundaries

- Every verifier declares a fixed list of named checks. `reward = 1.0` iff
  `checks_passed == checks_total`; otherwise `reward = 0.0`. There is no
  partial-credit reward (`partial_score` is diagnostic only).
- Verifiers are fail-closed: missing, corrupt, or unreadable artifacts produce
  `reward = 0.0` without crashing.
- In Harbor, the verifier runs in a separate container
  (`[verifier] environment_mode = "separate"`) against collected artifacts.
- In OSWorld, the `osw_task_verifier` metric extracts the artifact bundle and
  invokes the same `verify.py` in a host subprocess with `ARTIFACT_ROOT` and
  `VERIFIER_DIR` set.
- Both formats use the same task images, instructions, verifier files, and
  success condition. Isolated Oracle/NOP runs produce identical rewards and
  check counts.
- Independent mutation matrices (Oracle, NOP, positive/negative mutation,
  contradiction, negation, duplicate, missing, extra, cross-file inconsistency,
  adversarial corrupt input, regression) declare expected rewards
  independently of the verifier under test.

## Release Evidence

Validated from the public repository contents on a native `linux/arm64`
Docker host (Harbor 0.27.0, OSWorld commit `824274da...`):

| Check | Result |
|---|---|
| Harbor Oracle / NOP, all three tasks | Oracle 1.0 (87/87, 48/48, 21/21); NOP 0.0 (3/87, 23/48, 1/21) |
| Official OSWorld `DesktopEnv` Oracle / NOP | Same rewards and check counts as Harbor for all three tasks |
| Dual-format instruction / UUID / artifact consistency | PASS |
| Verifier mutation matrix (public demo tasks) | 63/63 cases PASS (task_01 18, task_03 29, task_05 16) |
| Guard security matrix | 14/14 PASS |
| GUI / PyAutoGUI behavior matrix | 12/12 PASS |
| Dataset integrity (`tools/verify_dataset.py`) | ALL PASS |
| `CHECKSUMS.sha256` verification | All payload files verified |

Detailed results and residual risks are published in the release notes and
package documentation.

## Process Guard and Security

Guarded task applications run as `oai` under `desktop_guard.py` (Landlock
filesystem/execute/TCP rules + seccomp `SECCOMP_RET_TRACE` exec mediation with
ptrace supervision and tracee-view `openat2` inode resolution), with per-app
profiles and isolated Python startup (`-I -S -B`).

The OSWorld adapter defaults to **strict** mode: model actions are limited to
guarded Python `pyautogui` commands; bash/shell/non-Python requests return HTTP
403. Setting `OSWORLD_ADAPTER_ALLOW_BASH=1` enables official bash-capable
agents in a compatibility mode that is explicitly **not GUI-only**.

Residual boundaries and out-of-scope threats are listed in
[`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md).

## Environment and Reproducibility

- Base image: `debian:bookworm-slim@sha256:e67eeead...` with fixed Debian
  snapshot `20261215T000000Z`; minimal XFCE session (xfwm4 only), Xvfb,
  xdotool, wmctrl, scrot, Python 3.11, Pillow, DejaVu fonts.
- Task images: `osw-v3-task_01:latest` (LibreOffice Calc + openpyxl),
  `osw-v3-task_03:latest` (Chromium + HarborOps app), `osw-v3-task_05:latest`
  (Thunar/Mousepad/Xpdf/Ristretto/File Roller/p7zip/zip/unzip + reportlab).
- Verifier images: pinned `python:3.12-slim` digest + pinned PyPI packages
  (`openpyxl==3.1.5`, `pypdf==5.1.0`).
- Initial state is generated deterministically by root-run `init_state.py`
  scripts (fixed zip timestamps and document metadata).
- The prebuilt arm64 image archive is a GitHub Release asset; source builds
  use `harbor/build.sh` (network required for the fixed Debian snapshot and
  verifier pip dependencies).
- `tools/verify_dataset.py` checks bundle/index/checksum/task/OSWorld
  consistency; `CHECKSUMS.sha256` covers every payload file and the image
  archive.

## Field and Leakage Boundaries

- The agent-facing prompt is `harbor/tasks/<dir>/instruction.md` (identical to
  the OSWorld task JSON `instruction`). Do not feed other task files to an
  agent under evaluation.
- Answer-bearing or verifier-side files are not copied into the agent's task
  container: `tests/verify.py`, `tests/expected.json`, `tests/golden/`, and
  `solution/solve.sh` stay on the verifier/host side. `tests/` is only used by
  the separate verifier container or host-side metric.
- `environment/init_state.py` and task apps are root-owned (`700`) inside the
  task image; the agent runs as `oai`.
- In `INDEX.jsonl` and `bundle.json`, metadata and digests are for evaluation
  tooling and are not intended as model input.

## Difficulty Calibration Disclosure

**Multi-model difficulty calibration: NOT RUN / NOT VERIFIED.** L3/L4 labels
are rubric-based complexity labels. Do not use them for leaderboard or
multi-model ranking claims until a calibration campaign is executed (design in
[`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)).

## License and Third-Party Content

- Task content, verifiers, adapters, guard, and docs: Tuchong AI Lab
  proprietary; public demo licensed for non-commercial academic research and
  evaluation (see `LICENSE`).
- Third-party runtime software (Debian packages, LibreOffice, Chromium, XFCE,
  Thunar, Mousepad, Xpdf, Ristretto, File Roller, p7zip, zip/unzip, Python
  libraries) remains under its own license. See `THIRD_PARTY_NOTICES.md`.
- The upstream OSWorld harness is external Apache-2.0 software and is not
  vendored.

## Known Limitations

See [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md). Key items:

- Guarded runtime verified on `linux/arm64` only; native `x86_64` is NOT
  CERTIFIED.
- Multi-model difficulty calibration was not run.
- Strict OSWorld adapter mode supports Python-pyautogui agents only; compat
  bash mode is not GUI-only.
- Stock upstream `run.py` does not load the flat demo layout directly; use
  `osworld/adapter/run_task.py`.
- Oracle solutions are programmatic, not click-by-click GUI trajectories.
- PyAutoGUI `locate*` is exact template matching only.
- This demo is a 3-task subset and does not represent the full benchmark
  distribution.
