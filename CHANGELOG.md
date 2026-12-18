# Changelog

All notable changes to the public Tuchong-OSWorld demo dataset are documented
here. Versions follow the Tuchong-OSWorld dataset release version.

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
