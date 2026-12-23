# Recording Dataset Format (v3.2.0)

This document describes the recorded-run dataset under [`recordings/`](../recordings/README.md) added in **v3.2.0**: one complete, continuously captured GUI run per task, aligned with the original agent trajectory from the same Harbor trial.

## Directory layout

```text
recordings/
├── README.md
├── MANIFEST.json                     # counts, per-task metadata, per-file SHA-256
└── task_01/ … task_05/
    ├── README.md                     # per-task summary, key actions, links
    ├── recording.mp4                 # full continuous GUI recording (H.264 / MP4)
    ├── trajectory.json               # ATIF-v1.8 trajectory (same trial)
    ├── screenshot_*.webp             # observation screenshots referenced by trajectory.json
    ├── final_answer.txt              # agent's terminal answer, if present
    ├── alignment.json                # step/action ↔ video timeline alignment
    ├── alignment_verification.json   # frame-vs-screenshot verification report
    ├── recording_metadata.json       # recorder provenance: start/end/heartbeat, ffmpeg args
    ├── summary.json                  # normalized run + video + verification summary
    ├── verifier/                     # reward.json, checks.json, test-stdout.txt
    └── artifacts/                    # task artifacts collected by Harbor
```

## Task definitions and environment

- Task definitions, instructions, initialization scripts, verifiers, expected values, and environment Dockerfiles are the repository's current v3.0.0 task packages under `harbor/tasks/task_0X_*/`; OSWorld-compatible JSONs are under `osworld/`.
- Task packages are unchanged from v3.1.0. Recordings were captured on the exact loaded v3.1.0 task images plus a **recording-only overlay** (adds `ffmpeg` and `/usr/local/bin/screen_recorder.py`; replaces the keepalive `sleep infinity` with the recorder process). No task logic, initial state, guard, verifier, or expected value was changed.
- The official verifier ran in Harbor's separate verifier container against the collected artifacts; reward semantics are unchanged (`reward = 1.0` iff all fixed checks pass).

## Video capture method and parameters

- Capture command (inside the task container): `ffmpeg -f x11grab -draw_mouse 1 -framerate 15 -video_size 1280x800 -i :1.0 -use_wallclock_as_timestamps 1 -c:v libx264 -preset ultrafast -crf 20 -pix_fmt yuv420p -g 15 -movflags +frag_keyframe+empty_moov+default_base_moof -flush_packets 1 -f mp4 /logs/agent/recording.mp4`.
- Start: recorder waits for the X11 socket `/tmp/.X11-unix/X1` to appear during environment initialization (before the agent's first turn; usually ~5 s of GUI/window startup is captured).
- Stop: Harbor stops the task container after the agent phase. Because the container may be terminated abruptly, the raw fragmented MP4 is continuously flushed at 1-second keyframe boundaries; a 0.5 s heartbeat in `recording_metadata.json` records liveness. Up to ~2 s of the final static screen can remain unflushed; the last encoded frame was verified against the final observation screenshot (`summary.json` → `video.coverage`).
- Published file: the raw capture is retained outside the repository. `recording.mp4` is normally a **lossless stream-copy remux** (`-c copy -movflags +faststart`) of the raw H.264 stream. When the lossless file exceeds the repository size budget, a single one-pass transcode from the raw capture is used and recorded in `summary.json` → `video.published_encoding` (including CRF/preset), while the raw capture remains archived.
- Video properties: 1280×800, 15 fps target, H.264 (`yuv420p`), no audio track, mouse cursor drawn by x11grab. No watermark, subtitles, or promotional packaging.

## Trajectory format (ATIF-v1.8)

`trajectory.json` preserves the original Harbor `computer-1` ATIF JSON verbatim (not converted or trimmed):

| Field | Meaning |
|---|---|
| `schema_version` | `ATIF-v1.8` (for these runs) |
| `session_id` | Harbor agent session UUID |
| `agent` | `{name, version, model_name}` (`computer-1` v1.0.0 / `anthropic/deepseek-v4.1-flash`) |
| `steps[]` | Ordered steps: `step_id`, `timestamp` (UTC), `source` (`user`/`agent`/`system`), `message`, `reasoning_content`, `tool_calls` (action type + parameters), `observation` (text + image references), `metrics` |
| `final_metrics` | Aggregate token usage reported by Harbor |
| `extra.early_termination_reason` | e.g. `task_complete` |

Action parameters in `tool_calls[].arguments` use the Harbor `computer_action` schema: `click`, `double_click`, `right_click`, `type`, `keypress`, `scroll`, `drag`, `zoom`, `navigate`, `wait`, `done`, plus `mark_task_complete`. Observation images are relative paths (`screenshot_epN.webp`) resolved next to `trajectory.json`.

`summary.json` records normalized run fields (`task_id`, `record_type`, `run.{job_name,trial_name,model,agent,started_at,finished_at,reward,checks_passed,checks_total,goal_checks_passed,goal_checks_total,trajectory_steps,screenshot_count,final_answer}`), full video properties (`video`), and `alignment_verification`.

## Alignment semantics (`alignment.json`)

- `clock_anchor`: recording start/end UTC + epoch from `recording_metadata.json`, first/last trajectory timestamps, and coverage flags. The wall clock is shared between the recorder and Harbor's UTC timestamps.
- `video_offset_seconds = parse_utc(step.timestamp) − recording_start_epoch`; `video_time = step_timestamp − recording_start_epoch` (linear, no fabricated timestamps).
- **Important timestamp semantics:** Harbor writes each agent step timestamp **after** the action is executed and the post-action screenshot is captured. Therefore an action's visible effect lies inside `action_window_seconds` (from the previous step timestamp to the current timestamp) and the recorded offset identifies the post-action state, not the exact input instant. Tolerance is stated as ±2 s; the frame verification report measures actual agreement at 0.5 s sampling (see `alignment_verification.json`).
- `steps[]`: all trajectory steps with `step_id`, `source`, `timestamp`, `video_offset_seconds`, `within_video_duration`, bracketed `action_window_seconds` for agent steps, normalized `tools[]` (`function_name`, `action_type`, `arguments`), and observation `screenshots[]`.
- `key_actions[]`: curated domain-relevant steps with `label`, `step_id`, `timestamp`, `video_time_seconds`, window, tools, and screenshots.
- `alignment_verification.json`: independent check that samples the published MP4 every 0.5 s and compares each full-frame observation screenshot (160×100 RGB Pearson correlation) to every sampled frame. It reports correlation at the claimed time, best-local-lag within ±5 s, and static-plateau ambiguity. Zoom-crop screenshots (not full 1280×800 frames) are skipped and counted.
- Terminal `done`/`mark_task_complete` steps can fall after the last flushed video frame; this is marked with `within_video_duration: false` and a dagger (†) in READMEs, and the final video frame is qualitatively checked against the final observation screenshot (`final_frame_matches_last_screenshot`).

## MANIFEST.json

`recordings/MANIFEST.json` lists:

- `runner` / `capture`: provenance and capture settings; `definition`: success/completed_trial definitions;
- `task_summary.task_0X`: record type, reward, check counts, trajectory steps/screenshots, trajectory SHA-256, video properties (file, SHA-256, size, duration, resolution, fps, codec, frames, encoding mode, coverage), alignment key-action count and verification summary, links;
- `counts`: tasks, success/completed counts, videos, total video bytes/duration, trajectory steps, screenshots;
- `files[]` / `file_count` / `total_bytes`: every file under `recordings/` (except `MANIFEST.json`) with path, size, SHA-256.

Each task's `verifier/` preserves `reward.json`, `checks.json`, and `test-stdout.txt`; `artifacts/` holds the Harbor-collected task outputs. Root `CHECKSUMS.sha256` covers all recordings payload files and `tools/verify_dataset.py` validates the recordings manifest, trajectories, screenshots, alignment, video hashes, and checksums.

## Limitations

- One recorded rollout per task, single model (`deepseek-v4.1-flash`), temperature 0.7, max_turns 360; not a multi-model difficulty calibration or pass@1 estimate.
- `task_01` is a completed non-success trial (86/87 checks): `pdf_has_transactions_header` failed because the model-exported PDF truncated the Transactions header at column J (`Amount (UDuplicate?`). Five recorded retries reproduced this limitation (best 86/87); the packaged run is a best complete recorded attempt and no success is claimed.
- Screen capture only (no audio); recorded from Xvfb inside the container, not a hardware-captured desktop.
- Alignment is wall-clock-derived and approximate (nominal ±2 s tolerance; exact per-input event timestamps are not emitted by the agent runtime). Independent 0.5 s frame-vs-screenshot checks are reported per task in `alignment_verification.json`; mean claimed-time correlation and local ±5 s matching are listed in `recordings/README.md`. Long captures can show several seconds of capture-timing jitter, so treat offsets as approximate and use the verification report for step-level confidence.
- Container teardown is abrupt: the last 1–2 s of static final screen may not be flushed into the raw capture, but the last encoded frame was verified to match the final observation screenshot.
- Recordings were captured on `linux/arm64` Docker (same verified architecture as the task environment); native x86_64 remains uncertified for the guarded runtime.
- Raw fragmented captures are retained outside the repository; published videos may be size-capped transcodes from raw where documented in `summary.json`.
