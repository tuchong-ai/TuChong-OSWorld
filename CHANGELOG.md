# Changelog

All notable changes to the public Tuchong-OSWorld dataset are documented
here. Versions follow the Tuchong-OSWorld dataset release version.

## v3.2.0 — 2026-12-22

Recorded-run release: full-length continuous GUI recordings for all five tasks,
with synchronized success trajectories, alignment maps, verifier results, and
artifacts from the same Harbor executions.

### Added

- `recordings/task_01` … `recordings/task_05`: one recorded trial per task, each
  containing `recording.mp4` (continuous real-X11 desktop capture, 1280×800,
  15 fps target, H.264/yuv420p, mouse cursor drawn), `trajectory.json` (original
  ATIF-v1.8 trajectory from the same trial), `screenshot_*.webp`,
  `alignment.json`, `alignment_verification.json`, `recording_metadata.json`,
  `summary.json`, `verifier/`, `artifacts/`, and a task `README.md`.
- `recordings/MANIFEST.json` and `recordings/README.md`: machine-readable index
  (counts, video parameters, per-file SHA-256) and usage documentation.
- `docs/RECORDING_FORMAT.md`: capture method, video parameters, trajectory
  fields, alignment semantics, verification method, and limitations.
- Root `README.md` / `README.zh-CN.md`: Recorded Runs section with per-task
  Trajectory, Recording, Result links and video parameter tables.
- `INDEX.jsonl`, `bundle.json`, `DATA_CARD*.md`: v3.2.0 release metadata,
  recording paths, rewards, check counts, durations, and sizes.
- `tools/verify_dataset.py`: recorded-run dataset validation (manifest, task
  directories, trajectories, screenshot references, video hashes, alignment,
  per-file manifest hashes, INDEX/bundle consistency).

### Recorded results

- `task_01` — reward 0.00 (86/87 checks), 124 trajectory steps, 124 screenshots, 10:06 video (20.5 MB).
- `task_02` — reward 1.00 (70/70 checks), 141 trajectory steps, 135 screenshots, 16:33 video (42.6 MB).
- `task_03` — reward 1.00 (48/48 checks), 46 trajectory steps, 46 screenshots, 2:41 video (20.3 MB).
- `task_04` — reward 1.00 (26/26 checks), 70 trajectory steps, 69 screenshots, 4:57 video (33.8 MB).
- `task_05` — reward 1.00 (21/21 checks), 165 trajectory steps, 165 screenshots, 13:58 video (11.9 MB).

### Notes

- Task packages remain version `3.0.0`; instructions, initialization scripts,
  guards, verifiers, expected values, and scoring logic are unchanged from
  v3.1.0. The capture environment was a recording-only overlay (adds `ffmpeg`
  and a screen recorder to the exact v3.1.0 task images).
- Recordings are continuous `ffmpeg x11grab` captures of the real Xvfb desktop
  from environment initialization to Harbor container shutdown — not
  screenshot slideshows, trajectory replays, or edited highlights. Raw
  fragmented captures are retained outside the repository; published MP4s are
  lossless stream-copy remuxes or documented one-pass size-cap transcodes.
- The v3.1.0 historical trajectory dataset under `trajectories/` (3 success +
  13 model-failure trajectories) is preserved unchanged.
- `LICENSE` scope wording was extended to cover the v3.2.0 Tuchong-authored
  recordings, trajectories, and alignment metadata; third-party components and
  model outputs remain governed by their own terms.
- Post-v3.1.0 documentation corrections (`02c11be`) are included in this
  release.

## Unreleased — post-v3.1.0 audit documentation corrections

- Corrected v3.0.0 leftovers in `README.md` / `README.zh-CN.md` (five task
  images, all five tasks in `harbor/dataset.toml`, flat task layout).
- Clarified trajectory layout: every attempt has `trajectory.json`,
  screenshots, `verifier/`, `artifacts/`, `final_answer.txt`, and
  `summary.json`; `episodes/` logs are present in the recorded failure
  attempts (13/13) and absent from success attempts (0/3).
- Corrected screenshot wording: 2,232 WebP files total = 2,216 observation
  references + 16 initial screenshots.
- Clarified `CHECKSUMS.sha256` scope (7,202 checksummed payload files;
  `README*`, `LICENSE`, `CITATION.cff`, `.gitignore`, `assets/`, and
  `CHECKSUMS.sha256` itself excluded by design) and the `shasum` behavior
  before the Release image archive is downloaded.
- Replaced the stale `RELEASE_AUDIT.md` reference in
  `docs/VERIFIER_SPEC.md`; fixed the `osworld/adapter/run_task.py --task`
  help text and the `tools/verify_dataset.py` "demo tasks" message.
- Added missing third-party notices (`python-docx`, `reportlab`, Debian
  Python packages, and Harbor's external `computer-1` agent template).
- No task instructions, verifier code, expected values, Docker images, or
  trajectory data changed.
- Open legal/owner confirmations still required: `LICENSE` scope for
  v3.1.0 content, the GPL-2.0-or-later `tap-file-roller.c` helper, and
  third-party model-output/Harbor-prompt rights in the trajectory dataset.

## v3.1.0 — 2026-12-18

Public release expansion: all five Tuchong-OSWorld 3.0 tasks are now public,
and the real-model GUI trajectory dataset is included.

### Added

- `task_02_incident_postmortem` (LibreOffice Writer + Mousepad, L3, 70 fixed
  checks) and `task_04_workshop_scheduling` (Chromium + ScheduleHub, L4, 26
  fixed checks):
  - Harbor-native packages under `harbor/tasks/`.
  - OSWorld-compatible task JSONs under
    `osworld/evaluation_examples/examples/libreoffice_writer/task_02.json` and
    `osworld/evaluation_examples/examples/chrome/task_04.json`.
  - Corresponding entries in `osworld/task_index.json`,
    `osworld/task_images.json`, UUID lists, `harbor/dataset.toml`,
    `images/images.jsonl`, `INDEX.jsonl`, and `bundle.json`.
- Real-model trajectory dataset under `trajectories/`:
  - **16 trajectories total** — **3 success trajectories** (official
    `reward=1.0`: task_03, task_04, task_05) and **13 curated model-failure
    trajectories** (validly graded rollouts with `reward<1.0` attributable to
    model behavior; task_01 6, task_02 3, task_05 4).
  - **2,232 WebP screenshots**; per-attempt `trajectory.json` (ATIF),
    `episodes/`, `verifier/`, `artifacts/`, `final_answer.txt`, and `summary.json`.
  - Per-task layout `trajectories/task_0X/{success,failed/<attempt_label>}/`;
    each OSWorld task JSON's `trajectory` field points to the matching
    `trajectories/task_0X` directory.
  - `trajectories/MANIFEST.json` (counts, paths, per-file hashes),
    `trajectories/README.md`, and `docs/TRAJECTORY_FORMAT.md` (definitions,
    field reference, parsing/usage examples, integrity checks).
- GitHub Release `v3.1.0` with the updated prebuilt `linux/arm64` image archive
  covering the shared base and all five task images.

### Changed

- Public repository now exposes all five accepted 3.0 tasks (4 categories,
  252 fixed verifier checks: 87 / 70 / 48 / 26 / 21; 380 estimated GUI actions;
  difficulty labels L3 ×3, L4 ×2) in both Harbor-native and OSWorld-compatible
  formats. Task packages keep version `3.0.0`; `v3.1.0` is the public
  packaging/trajectory release version.
- Updated `README.md`, `README.zh-CN.md`, `DATA_CARD.md`,
  `DATA_CARD.zh-CN.md`, format/security/verifier/environment docs,
  `harbor/README.md`, `osworld/README.md`, `images/README.md`, `NOTICE`,
  `CITATION.cff`, `tools/verify_dataset.py`, `CHECKSUMS.sha256`, and
  `bundle.json` for the five-task release and trajectory dataset.
- `tools/verify_dataset.py` now validates the trajectory manifest, per-task
  counts, ATIF JSON files, screenshot references, record metadata, and
  `CHECKSUMS.sha256` coverage in addition to task/OSWorld consistency.
- Public release evidence records 5/5 Harbor and 5/5 official OSWorld
  Oracle/NOP checks, 104/104 verifier mutation cases, 14/14 guard security
  cases, and 12/12 GUI/PyAutoGUI behavior cases on `linux/arm64`.

### Not changed

- Task instructions, environments, verifier code, expected-value files,
  golden fixtures, and scoring logic for the five tasks are unchanged from the
  accepted 3.0 artifacts.
- `LICENSE` was not modified in this release (see the file for the current
  license terms).
- Guarded runtime remains verified on `linux/arm64` only; native `x86_64` is
  NOT CERTIFIED and multi-model difficulty calibration has NOT been run.

### Trajectory limitations

- The trajectory collection is not task-balanced: `task_01` and `task_02` have
  no official `reward=1.0` success trajectory in this release, and
  model-failure examples are concentrated in `task_01`, `task_02`, and
  `task_05`. Environment/tooling failures, aborted runs, and verifier
  false-negative cases are excluded from `failed/`.

## v3.0.0 — 2026-12-18

First public demo release of Tuchong-OSWorld, derived from the
acceptance-verified Tuchong-OSWorld 3.0 final release.

### Added

- Public demo subset with three independently runnable GUI tasks:
  - `task_01_vendor_reconciliation` — LibreOffice Calc, L3, 87 verifier checks.
  - `task_03_order_exceptions` — Chromium + local HarborOps ERP app, L4, 48 verifier checks.
  - `task_05_inbox_triage` — desktop GUI apps (Thunar, Mousepad, Xpdf, Ristretto, File Roller), L3, 21 verifier checks.
- Dual-format delivery: Harbor-native task packages under `harbor/` and
  OSWorld-compatible task JSONs plus adapter under `osworld/`.
- Shared guarded desktop runtime (`harbor/common/`): Landlock + ptrace/seccomp
  exec guard, per-app profiles, archive dispatcher, and PyAutoGUI X11 shim.
- `INDEX.jsonl`, `bundle.json`, `CHECKSUMS.sha256`, `images/images.jsonl`,
  `tools/verify_dataset.py`, `DATA_CARD.md`, `DATA_CARD.zh-CN.md`,
  `CITATION.cff`, `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md`, and
  `docs/`.
- GitHub Release `v3.0.0` with the prebuilt `linux/arm64` demo image archive.

### Packaging changes relative to the internal v3.0.0 delivery tree

Task instructions, verifier code, expected-value files, golden fixtures,
initialization scripts, and scoring logic are unchanged. Only repository
layout and packaging metadata were adapted for the public demo:

- Selected the three public demo tasks; the full benchmark retains additional
  tasks that are not part of this repository.
- Moved Harbor task packages under `harbor/tasks/` and renamed the OSWorld
  package directory from `osworld-native/` to `osworld/`; updated the
  corresponding path metadata in `task.toml` (`osworld_native_task`), OSWorld
  task JSONs (`evaluator.options.task_dir`), `task_index.json`,
  `task_images.json`, and adapter path constants.
- Updated OSWorld task JSON `source` metadata to
  `Tuchong AI Lab (Tuchong-OSWorld v3.0.0)`.
- Set the verifier image default `PIP_INDEX_URL` to `https://pypi.org/simple`
  (still overridable via `--build-arg`).
- Rewrote READMEs, docs, data cards, license, citation, and metadata for the
  public release.
- Rebuilt and revalidated the environment images, verifiers, Harbor runs, and
  OSWorld harness runs from the public repository contents.

### Known limitations at release

- Guarded runtime verified on `linux/arm64` only; native `x86_64` is **NOT
  CERTIFIED**.
- Multi-model difficulty calibration has **NOT** been run; L3/L4 labels are
  rubric-based complexity labels.
- OSWorld strict adapter mode exposes Python-pyautogui actions only; official
  bash-capable agents require explicit `OSWORLD_ADAPTER_ALLOW_BASH=1` compat
  mode, which is not GUI-only.
- Stock upstream OSWorld `run.py` cannot load the flat task index layout
  directly; use `osworld/adapter/run_task.py` or install the adapter.
- PyAutoGUI `locate*` performs exact template matching only.
- Full from-scratch Docker builds require network access to
  `snapshot.debian.org` and `pypi.org`.

See `docs/KNOWN_LIMITATIONS.md` and `DATA_CARD.md` for details.
