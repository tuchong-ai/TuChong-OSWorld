# Data Card

## Dataset Overview

- **Name:** Tuchong-OSWorld 3.2.0 — Public Release (`tuchong-ai-lab/tuchong-osworld-demo-v3`)
- **Scale:** all five tasks from the acceptance-verified Tuchong-OSWorld 3.0.0 release (task packages remain version `3.0.0`); **16 historical real-model trajectories** from v3.1.0 (**3 success**, **13 model-failure**, 2,232 WebP screenshots); and the **v3.2.0 recorded-run dataset** with **5 full-length continuous GUI recordings** and **5 synchronized trajectories** (546 steps, 539 screenshots, 2895.0 s of MP4, 129.2 MB; 4 success / 1 completed).
- **Formats:** Harbor-native task packages (`harbor/`), OSWorld-compatible task JSONs + adapter (`osworld/`), historical trajectory dataset (`trajectories/`), and recorded-run dataset (`recordings/`; H.264 MP4 + ATIF trajectory + alignment JSON).
- **Categories:** `libreoffice_calc` (1), `libreoffice_writer` (1), `chrome` (2), `os` (1).
- **Applications:** LibreOffice Calc; LibreOffice Writer with Mousepad; Chromium with the local HarborOps ERP app; Chromium with the local ScheduleHub app; Thunar, Mousepad, Xpdf, Ristretto, and File Roller.
- **Task types:** spreadsheet reconciliation; policy-based postmortem document authoring; browser ERP exception resolution with collateral-invariant preservation and handoff email; cross-timezone workshop constraint scheduling; desktop inbox triage with duplicate handling, archive creation, and CSV reporting.
- **Environments:** shared Debian bookworm desktop base (`osworld-v3-base:1.0.0`) plus five task images, built from a pinned `debian:bookworm-slim` digest and fixed Debian snapshot `20261215T000000Z`. Verified architecture: `linux/arm64`.
- **Verifiers:** fixed-checklist Python verifiers with 252 total checks (87 / 70 / 48 / 26 / 21); reward 1.0 iff every check passes.
- **Source:** tasks, fixtures, verifiers, guard, adapter, and trajectories authored/produced by Tuchong AI Lab. Task fixtures are generated from code; no third-party creative content is included.
- **License:** TuChong-OSWorld 3.0 Public Demo Dataset License — free for non-commercial academic research and evaluation, no redistribution, citation required; commercial use requires a written license.
- **Release:** tag `v3.2.0` (records release), 2026-12-22; task packages version `3.0.0`; prior release tag `v3.1.0` (public tasks + historical trajectories), 2026-12-18.

## Task Inventory

| Task ID | Task | Category | Difficulty (rubric) | Verifier checks | Est. actions | OSWorld UUID | Success trajectories | Failure trajectories |
|---|---|---|---|---|---:|---|---:|---:|
| `task_01` | Vendor Ledger Reconciliation | `libreoffice_calc` | L3 | 87 (84 goal / 3 invariant) | 70 | `225cdfa1-318a-5b95-881d-6fac622f0b96` | 0 | 6 |
| `task_02` | Incident Postmortem Finalization | `libreoffice_writer` | L3 | 70 (70 goal / 0 invariant) | 80 | `c037cce0-c8c0-5a91-ba79-0a44aa9de220` | 0 | 3 |
| `task_03` | HarborOps Order Exception Resolution | `chrome` | L4 | 48 (25 goal / 23 invariant) | 80 | `7847b4cd-67e2-5919-ae0c-c4b79bbd379b` | 1 | 0 |
| `task_04` | Workshop Scheduling | `chrome` | L4 | 26 (15 goal / 11 invariant) | 60 | `b7844d65-5251-5704-b035-392392c6a03a` | 1 | 0 |
| `task_05` | Inbox Triage and Archive | `os` | L3 | 21 (20 goal / 1 invariant) | 90 | `917728c9-d6f6-53cb-9f3d-77e60376889a` | 1 | 4 |

Per-task summaries, paths, digests, and Oracle/NOP results are in
`INDEX.jsonl`; trajectory index/hashes are in `trajectories/MANIFEST.json`.

## Trajectory Dataset

- **Success trajectory:** completed rollout with official score `reward=1.0`
  (all fixed verifier checks passed).
- **Model-failure trajectory:** completed rollout with a valid grading result
  (`reward_valid=true`, no environment exception) and `reward<1.0` attributable
  to the model's own output or actions. Environment/tooling failures, aborted
  runs, and verifier false-negative cases are excluded.
- **Counts:** `task_01` 0 success / 6 failure; `task_02` 0 / 3; `task_03` 1 / 0;
  `task_04` 1 / 0; `task_05` 1 / 4; total **3 success / 13 failure / 16
  trajectories**, **2,232 screenshots**.
- **Layout:** `trajectories/task_0X/{success, failed/<attempt_label>}/`; every
  attempt includes `trajectory.json` (ATIF JSON), `screenshot_*.webp`,
  `verifier/`, `artifacts/`, `final_answer.txt`, and `summary.json`; recorded
  failure attempts also include `episodes/` prompt/response logs.
  OSWorld task JSON `trajectory` fields point to the matching
  `trajectories/task_0X` directories.
- **Provenance:** Harbor 0.27.0, agent `computer-1` v1.0.0, model
  `anthropic/deepseek-v4.1-flash` (`anthropic_messages`), screenshots enabled,
  1280×800, temperature 0.7, no explicit `reasoning_effort`/thinking budget.
  See `trajectories/README.md` and `docs/TRAJECTORY_FORMAT.md` for field details
  and usage examples.


## Recorded Runs (v3.2.0)

- **Contents:** one continuously captured real-GUI run per task under
  `recordings/task_0X/`: `recording.mp4` (full interaction video),
  `trajectory.json` (original ATIF-v1.8 trajectory from the same trial),
  `screenshot_*.webp`, `alignment.json`, `alignment_verification.json`,
  `recording_metadata.json`, `summary.json`, `verifier/`, and `artifacts/`.
- **Results:** 4 of 5 recorded runs achieved official `reward=1.0` and 1 completed non-success trial is preserved with full recordings; per task: task_01 reward 0.00 (86/87); task_02 reward 1.00 (70/70); task_03 reward 1.00 (48/48); task_04 reward 1.00 (26/26); task_05 reward 1.00 (21/21).
- **`task_01` result note:** completed non-success trial (86/87); only failed check is `pdf_has_transactions_header` because the model exported the PDF with the Transactions header truncated at column J (`Amount (UDuplicate?`). Five complete recorded retries reproduced the limitation (best 86/87; also 84/87 and 59/87); the packaged run is a best complete recorded attempt. No success is claimed; recording, trajectory, verifier result, and artifacts are from the same trial.
- **Video:** 1280×800, 15 fps target, H.264 (yuv420p), mouse cursor drawn, no audio; total
  2895.0 s, 129.2 MB across 5 MP4 files.
- **Capture:** container-side `ffmpeg -f x11grab` continuous capture of real Xvfb
  `:1` from GUI initialization (before the first agent turn) to Harbor task-container
  shutdown; raw fragmented captures retained outside the repository; published MP4s are
  lossless stream-copy remuxes or documented one-pass size-cap transcodes from raw.
  The recording-only overlay adds `ffmpeg` + recorder to the exact v3.1.0 task image;
  task logic, initial state, guard, verifier, expected values, and artifacts are unchanged.
- **Alignment:** wall-clock anchor from `recording_metadata.json`; step offsets are
  `step_timestamp − recording_start_epoch` with **±2 s** stated tolerance and bracketed
  `action_window_seconds` (ATIF step timestamps are recorded after action execution +
  post-action screenshot capture). Independent 0.5 s frame-vs-screenshot checks are in
  each task's `alignment_verification.json`; final video frames are compared with the
  final observation screenshots.
- **Provenance:** Harbor 0.27.0, `computer-1` v1.0.0,
  `anthropic/deepseek-v4.1-flash` (`anthropic_messages`), 1280×800, temperature 0.7,
  max_turns 360, one concurrent trial; task packages v3.0.0 (unchanged).
- **Machine-readable index:** `recordings/MANIFEST.json`; format and usage:
  `docs/RECORDING_FORMAT.md` and `recordings/README.md`.

## Public Release and Scope

All five tasks of Tuchong-OSWorld 3.0.0 are included in this public release,
along with the historical v3.1.0 trajectory dataset and the v3.2.0 recorded-run
dataset described above. The release includes
Harbor-native and OSWorld-compatible task packages, shared guarded runtime,
initialization scripts, Oracle reference solutions, verifiers, expected-value
files, and documentation. Internal release-audit/validation dossiers, private
evaluation infrastructure, and custom datasets/services are not part of this
repository.

No task was simplified or weakened for the public release: instructions,
environments, verifiers, expected values, golden fixtures, and scoring logic
match the accepted 3.0 release. Task package version remains `3.0.0`; `v3.1.0`
adds public packaging for the remaining two tasks and the trajectory dataset.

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
- Trajectory success/failure labels are derived from the same verifier results;
  the trajectory set is a single-model exploratory collection, not a
  multi-model difficulty calibration.

## Release Evidence

Validated on a native `linux/arm64` Docker host (Harbor 0.27.0, OSWorld commit
`824274da89357f35f0be3d2dcb5c1f568c0ebf80`):

| Check | Result |
|---|---|
| Harbor Oracle / NOP, all five tasks | 5/5 Oracle = 1.0 (87/87, 70/70, 48/48, 26/26, 21/21); 5/5 NOP = 0.0 (3/87, 0/70, 23/48, 11/26, 1/21) |
| Official OSWorld `DesktopEnv` Oracle / NOP | Same rewards and check counts as Harbor for all five tasks |
| Dual-format instruction / UUID / artifact consistency | PASS |
| Verifier mutation matrix | 104/104 cases PASS (task_01 18, task_02 25, task_03 29, task_04 16, task_05 16) |
| Guard security matrix | 14/14 PASS |
| GUI / PyAutoGUI behavior matrix | 12/12 PASS |
| Dataset integrity (`tools/verify_dataset.py`) | ALL PASS (tasks + trajectories + checksums) |
| Trajectory dataset | 3 success / 13 model-failure / 16 total; counts, paths, checks, ATIF JSON, and 2,232 WebP screenshots validated (2,216 observation references + 16 initial screenshots) |
| Recorded runs (v3.2.0) | 5 recorded trials (4 success, 1 completed); 546 trajectory steps, 539 screenshots, 2895.0 s H.264 MP4 (129.2 MB); videos decoded, trajectory/image/alignment checks and manifest hashes PASS |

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
`docs/SECURITY_MODEL.md`.

## Environment and Reproducibility

- Base image: `debian:bookworm-slim@sha256:e67eeead...` with fixed Debian
  snapshot `20261215T000000Z`; minimal XFCE session (xfwm4 only), Xvfb,
  xdotool, wmctrl, scrot, Python 3.11, Pillow, DejaVu fonts.
- Task images: `osw-v3-task_01:latest` (LibreOffice Calc + openpyxl),
  `osw-v3-task_02:latest` (LibreOffice Writer + Mousepad),
  `osw-v3-task_03:latest` (Chromium + HarborOps app),
  `osw-v3-task_04:latest` (Chromium + ScheduleHub app),
  `osw-v3-task_05:latest` (Thunar/Mousepad/Xpdf/Ristretto/File Roller/p7zip/zip/unzip + reportlab).
- Verifier images: pinned `python:3.12-slim` digest + pinned PyPI packages
  (`openpyxl==3.1.5`, `pypdf==5.1.0`, `python-docx==1.1.2`).
- Initial state is generated deterministically by root-run `init_state.py`
  scripts (fixed zip timestamps and document metadata).
- The prebuilt arm64 image archive is a GitHub Release asset; source builds
  use `harbor/build.sh` (network required for the fixed Debian snapshot and
  verifier pip dependencies).
- `tools/verify_dataset.py` checks bundle/index/checksum/task/OSWorld/trajectory
  consistency; `CHECKSUMS.sha256` covers all 7,202 checksummed payload files
  and the image archive (metadata docs excluded by design).

## Field and Leakage Boundaries

- The agent-facing prompt is `harbor/tasks/<dir>/instruction.md` (identical to
  the OSWorld task JSON `instruction`). Do not feed other task files to an
  agent under evaluation.
- Answer-bearing or verifier-side files are not copied into the agent's task
  container: `tests/verify.py`, `tests/expected.json`, `tests/golden/`, and
  `solution/solve.sh` stay on the verifier/host side. `tests/` is only used by
  the separate verifier container or host-side metric.
- Each OSWorld task JSON's `trajectory` field points to the matching
  `trajectories/task_0X` directory; trajectory files are evidence/data and are
  not task inputs for runtime execution.
- `environment/init_state.py` and task apps are root-owned (`700`) inside the
  task image; the agent runs as `oai`.
- In `INDEX.jsonl` and `bundle.json`, metadata and digests are for evaluation
  tooling and are not intended as model input.

## Difficulty Calibration Disclosure

**Multi-model difficulty calibration: NOT RUN / NOT VERIFIED.** L3/L4 labels
are rubric-based complexity labels. The trajectory collection is a
single-model exploratory rollout set, not a calibrated pass-rate measurement.
Do not use the counts for leaderboard or multi-model ranking claims until a
calibration campaign is executed (design in `docs/DIFFICULTY_CALIBRATION.md`).

## License and Third-Party Content

- Task content, verifiers, adapters, guard, trajectories, and docs: Tuchong AI
  Lab proprietary; public release licensed for non-commercial academic research
  and evaluation (see `LICENSE`).
- Third-party runtime software (Debian packages, LibreOffice, Chromium, XFCE,
  Thunar, Mousepad, Xpdf, Ristretto, File Roller, p7zip, zip/unzip, Python
  libraries) remains under its own license. See `THIRD_PARTY_NOTICES.md`.
- The upstream OSWorld harness is external Apache-2.0 software and is not
  vendored.

## Known Limitations

- Guarded runtime verified on `linux/arm64` only; native `x86_64` is NOT
  CERTIFIED.
- Multi-model difficulty calibration was not run; L3/L4 labels are rubric-based.
- Trajectory collection is not task-balanced: `task_01` and `task_02` have no
  official `reward=1.0` success trajectory in this release, and model-failure
  examples are concentrated in `task_01`, `task_02`, and `task_05`.
- Strict OSWorld adapter mode supports Python-pyautogui agents only; compat bash
  mode is not GUI-only.
- Stock upstream `run.py` does not load the flat layout directly; use
  `osworld/adapter/run_task.py`.
- Oracle solutions are programmatic, not click-by-click GUI trajectories; real
  GUI rollouts are published under `trajectories/`.
- PyAutoGUI `locate*` is exact template matching only.
