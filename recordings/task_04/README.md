# task_04 — Workshop Scheduling

Recorded run (success) from the **TuChong-OSWorld v3.2.0** recorded-run dataset. All files in this directory come from a single Harbor trial (`task_04_workshop_scheduling__8XRde8g`) and its continuous desktop recording.

## Dataset contents

| Item | Link / value |
|---|---|
| Task definition | [`harbor/tasks/task_04_workshop_scheduling/task.toml`](../../harbor/tasks/task_04_workshop_scheduling/task.toml) |
| Instruction | [`instruction.md`](../../harbor/tasks/task_04_workshop_scheduling/instruction.md) |
| Environment | [`environment/Dockerfile`](../../harbor/tasks/task_04_workshop_scheduling/environment/Dockerfile) |
| Verifier | [`tests/verify.py`](../../harbor/tasks/task_04_workshop_scheduling/tests/verify.py) |
| Agent trajectory (ATIF JSON) | [`trajectory.json`](trajectory.json) |
| Full interaction recording | [`recording.mp4`](recording.mp4) |
| Action-to-video alignment | [`alignment.json`](alignment.json) |
| Alignment frame verification | [`alignment_verification.json`](alignment_verification.json) |
| Execution result | [`verifier/reward.json`](verifier/reward.json) · [`verifier/checks.json`](verifier/checks.json) |
| Run summary | [`summary.json`](summary.json) |
| Capture metadata | [`recording_metadata.json`](recording_metadata.json) |
| Collected artifacts | [`artifacts/`](artifacts/) |

## Result

| Field | Value |
|---|---|
| Outcome | Success |
| Reward | 1.0 |
| Checks passed | 26 / 26 |
| Goal checks passed | 15 / 15 |
| Partial score (diagnostic) | 1.0 |
| Early termination reason | `task_complete` |
| Agent / model | `computer-1` v1.0.0 · `anthropic/deepseek-v4.1-flash` (`anthropic_messages`) |
| Desktop / window | 1280×800 / 1280×800 |
| Run started / finished (UTC) | `2026-12-22T11:26:13.502928Z` / `2026-12-22T11:31:28.409628Z` |
| Trajectory steps / screenshots | 70 / 69 |
| Session ID | `af8d6d19-220e-48a1-9a74-b461be2d921e` |

## Recording

| Property | Value |
|---|---|
| File | [`recording.mp4`](recording.mp4) |
| Duration | 4:57 (297.0 s) |
| Resolution | 1280×800 |
| Frame rate | 15/1 fps |
| Video codec / pixel format | h264 / yuv420p |
| Frames | 4455 |
| Size | 33.8 MB (35444558 bytes) |
| SHA-256 | `5292a2de599cc1a8e82a65b009f4d4f9421e52b97c0e7ebe2781de44d81d2be7` |
| Published encoding | lossless_stream_copy_remux |
| Capture started / ended (UTC) | `2026-12-22T11:26:18.387280Z` / `2026-12-22T11:31:17.443357Z` |
| Final-frame / final-screenshot check | correlation 0.996883, MAE 1.6037 → `True` |

The recording is a continuous screen capture of the real Xvfb `:1` desktop via `ffmpeg -f x11grab` (mouse cursor drawn), started when the display appeared during environment initialization (before the agent's first turn) and run until Harbor shut down the task container. It is not a screenshot slideshow or trajectory replay. The raw fragmented capture is retained outside the repository; the published MP4 is derived from it as recorded in `summary.json` and `recording_metadata.json`.

## Trajectory and alignment

- `trajectory.json` is the original Harbor `computer-1` ATIF-v1.8 trajectory for this run (70 steps, 69 WebP observation screenshots, all referenced images present in this directory).
- `alignment.json` maps every trajectory step to wall-clock-derived video offsets (`video_time = step_timestamp − recording_start_epoch`) and brackets each action inside an `action_window_seconds`. Step timestamps are written after action execution and post-action screenshot capture, so action effects fall inside the window before the recorded timestamp; tolerance is stated as ±2 s.
- Frame verification (`alignment_verification.json`, 0.5 s sampling): 67 agent steps checked, mean screenshot/frame correlation 0.99928 at the claimed offset (min 0.99572); median local lag 0.414 s.

## Key actions

| Step | Video time (s) | Action | Screenshot | Frame check |
|---:|---:|---|---|---|
| 11 | 41.865 | Locate temporary workshop hold on Friday calendar — click (419,112) | `screenshot_ep9.webp` | corr 0.997 at claimed time |
| 15 | 59.648 | Delete temporary hold (Atlas, Fri 13 Feb 14:00-15:30) — click (1110,688) | `screenshot_ep13.webp` | corr 1.000 at claimed time |
| 17 | 66.589 | Open Book event form — click (640,279) | `screenshot_ep15.webp` | corr 1.000 at claimed time |
| 30 | 111.372 | First booking submit (rejected by form validation) — click (147,644) | `screenshot_ep28.webp` | corr 1.000 at claimed time |
| 45 | 176.453 | Select Atlas room with video/whiteboard equipment — click (89,646) | `screenshot_ep43.webp` | corr 0.999 at claimed time |
| 49 | 192.119 | Second booking submit (rejected: duration field) — click (147,694) | `screenshot_ep47.webp` | corr 1.000 at claimed time |
| 67 | 281.261 | Submit final valid booking — click (143,694) | `screenshot_ep65.webp` | corr 1.000 at claimed time |
| 68 | 287.757 | Verify Event booked and invitations sent confirmation — scroll | `screenshot_ep66.webp` | corr 0.997 at claimed time |
| 69 | 293.129 | Confirm task completion (done) — done, mark_task_complete | `screenshot_ep67.webp` | corr 0.997 at claimed time |

† Terminal `done` step recorded after the last captured video fragment; the final video frame matches the final observation screenshot (see Final-frame check above).
Frame check compares the key step's observation screenshot with the published video at the claimed wall-clock offset; where that correlation is below 0.95, the best matching frame within ±5 s is also reported (see `alignment_verification.json` for the full method and statistics).

## Capture provenance

- Study task package: same instruction, `init_state.py`, input files, guard, verifier, expected values, and scoring as the official v3.0.0 task package in this repository (task tree unchanged).
- Recording overlay: a recording-only copy of the task environment added `ffmpeg` and a screen-recorder process to the exact loaded v3.1.0 task image and replaced the keepalive process with the recorder. No task logic, initial state, or verifier behavior was modified.
- Verifier: executed by Harbor in its separate official verifier image against the collected artifacts; see [`verifier/`](verifier/).
- No credentials, temporary logs, or capture-tool debug dumps are included in this directory.
