# Known Limitations and Disclosures

1. **Difficulty calibration NOT RUN.** L3/L4 labels are rubric-based complexity
   labels, not multi-model pass-rate measurements. See
   [`DIFFICULTY_CALIBRATION.md`](DIFFICULTY_CALIBRATION.md).
2. **Native x86_64 guarded runtime NOT CERTIFIED.** The guarded runtime is
   verified on `linux/arm64` only. amd64 build success or emulation smoke is not
   certification. See [`ENVIRONMENT_BUILD.md`](ENVIRONMENT_BUILD.md).
3. **Five-task public release; rubric-based difficulty.** This repository
   contains all five tasks of Tuchong-OSWorld 3.0.0, but it is still a small
   benchmark with rubric-based L3/L4 labels. The real-model trajectory sets are
   not a multi-model calibration: the historical v3.1.0 `trajectories/`
   collection has `task_01` and `task_02` with no official `reward=1.0` success
   trajectory and concentrates model-failure examples in `task_01`, `task_02`,
   and `task_05`; v3.2.0 adds one recorded trial per task under `recordings/`
   with the results reported in each task README (not a pass@1 estimate).
4. **Strict OSWorld adapter is Python-pyautogui-only.** Official bash-capable
   OSWorld agents require explicit `OSWORLD_ADAPTER_ALLOW_BASH=1` compatibility
   mode, which is **not GUI-only** and must be reported separately.
5. **Stock upstream `run.py` layout.** `test_all.json`/`test_small.json` are
   flat UUID lists and task JSONs are named `task_0X.json`; use
   `osworld/adapter/run_task.py` or `adapter.install()` instead of pointing
   stock `run.py` directly at the directory.
6. **No VM/QEMU snapshot.** The OSWorld adapter uses a Docker provider; task
   JSON `snapshot` values are legacy metadata and reset starts a fresh
   container.
7. **Oracle solutions are programmatic.** `solution/solve.sh` scripts and
   trusted host-side Oracle execution are not click-by-click GUI trajectories;
   real GUI rollouts are published separately under `trajectories/` (see
   [`TRAJECTORY_FORMAT.md`](TRAJECTORY_FORMAT.md)).
8. **PyAutoGUI `locate*` is exact template matching.** Lower-confidence
   approximate visual matching is not implemented.
9. **Harmless official harness warning.** `Could not verify that X11 key
   auto-repeat is disabled.` may appear in strict mode because guarded Python
   cannot exec `gsettings`/`xset`; rewards and status are unaffected.
10. **Verifier image builds need PyPI** (or a prebuilt/cached image). Task
    images can be loaded from the Release archive, but the small verifier
    image is built from `tests/Dockerfile` on first use.
11. **D-Bus / X11 scope.** D-Bus session activation is restricted to
    root-owned service files; kernel or X11 client memory-corruption exploits
    are outside the dataset-level guard.
12. **Golden byte checks in task_05.** PDF/text/image/zip/CSV checks are
    byte-exact or structural as specified; alternative valid encodings beyond
    tested CSV BOM and ZIP_STORED are not promised.
13. **License is not legal advice.** Commercial, training, and redistribution
    rights require a separate written agreement; third-party license
    compliance (GPL/LGPL/MPL notices and source offers) remains the
    redistributor's responsibility.

14. **Recorded runs are single-trial.** `recordings/` contains one recorded
    rollout per task with a single model (`deepseek-v4.1-flash`, temperature 0.7,
    max_turns 360), not a multi-model or repeated-trial calibration.
15. **Screen recordings are video-only.** Captures come from the real Xvfb
    display inside the container (1280×800, 15 fps target, mouse cursor drawn,
    no audio track). They are not hardware-captured desktops.
16. **Alignment is wall-clock-derived and approximate.** ATIF step timestamps
    are written after action execution and post-action screenshot capture, so
    `alignment.json` brackets each action in an `action_window_seconds` and
    states a ±2 s tolerance. Independent 0.5 s frame-vs-screenshot checks are
    reported in `alignment_verification.json`.
17. **Fragment-boundary tail.** Because the task container is stopped abruptly,
    up to ~2 s of the final unchanged screen may not be flushed into the raw
    fragmented capture; the last encoded frame was verified to match the final
    observation screenshot (`summary.json` → `video.coverage`). Raw fragmented
    captures are retained outside the repository; published MP4s are lossless
    stream-copy remuxes or documented one-pass size-cap transcodes from raw.
18. **Recording overlay is capture-only.** Recorded runs used the exact v3.1.0
    task images plus `ffmpeg` and a screen recorder (the keepalive process was
    replaced by the recorder). Task instruction, initial state, guard, verifier,
    expected values, and scoring were unchanged.
