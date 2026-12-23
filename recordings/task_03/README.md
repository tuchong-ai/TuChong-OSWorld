# task_03 — HarborOps Order Exception Resolution

Recorded run (success) from the **TuChong-OSWorld v3.2.0** recorded-run dataset. All files in this directory come from a single Harbor trial (`task_03_order_exceptions__zx53Cqu`) and its continuous desktop recording.

## Dataset contents

| Item | Link / value |
|---|---|
| Task definition | [`harbor/tasks/task_03_order_exceptions/task.toml`](../../harbor/tasks/task_03_order_exceptions/task.toml) |
| Instruction | [`instruction.md`](../../harbor/tasks/task_03_order_exceptions/instruction.md) |
| Environment | [`environment/Dockerfile`](../../harbor/tasks/task_03_order_exceptions/environment/Dockerfile) |
| Verifier | [`tests/verify.py`](../../harbor/tasks/task_03_order_exceptions/tests/verify.py) |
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
| Checks passed | 48 / 48 |
| Goal checks passed | 25 / 25 |
| Partial score (diagnostic) | 1.0 |
| Early termination reason | `task_complete` |
| Agent / model | `computer-1` v1.0.0 · `anthropic/deepseek-v4.1-flash` (`anthropic_messages`) |
| Desktop / window | 1280×800 / 1280×800 |
| Run started / finished (UTC) | `2026-12-22T11:22:12.031719Z` / `2026-12-22T11:25:15.169596Z` |
| Trajectory steps / screenshots | 46 / 46 |
| Session ID | `21ac6f46-b54b-4b6f-8b07-82e99ceb5370` |

## Recording

| Property | Value |
|---|---|
| File | [`recording.mp4`](recording.mp4) |
| Duration | 2:41 (161.0 s) |
| Resolution | 1280×800 |
| Frame rate | 15/1 fps |
| Video codec / pixel format | h264 / yuv420p |
| Frames | 2415 |
| Size | 20.3 MB (21313942 bytes) |
| SHA-256 | `9887e34a90bfd302d2022d377e0c828d7a2360ea264a5500988bdb23e11f6126` |
| Published encoding | lossless_stream_copy_remux |
| Capture started / ended (UTC) | `2026-12-22T11:22:16.806933Z` / `2026-12-22T11:25:00.038437Z` |
| Final-frame / final-screenshot check | correlation 0.999523, MAE 1.5416 → `True` |

The recording is a continuous screen capture of the real Xvfb `:1` desktop via `ffmpeg -f x11grab` (mouse cursor drawn), started when the display appeared during environment initialization (before the agent's first turn) and run until Harbor shut down the task container. It is not a screenshot slideshow or trajectory replay. The raw fragmented capture is retained outside the repository; the published MP4 is derived from it as recorded in `summary.json` and `recording_metadata.json`.

## Trajectory and alignment

- `trajectory.json` is the original Harbor `computer-1` ATIF-v1.8 trajectory for this run (46 steps, 46 WebP observation screenshots, all referenced images present in this directory).
- `alignment.json` maps every trajectory step to wall-clock-derived video offsets (`video_time = step_timestamp − recording_start_epoch`) and brackets each action inside an `action_window_seconds`. Step timestamps are written after action execution and post-action screenshot capture, so action effects fall inside the window before the recorded timestamp; tolerance is stated as ±2 s.
- Frame verification (`alignment_verification.json`, 0.5 s sampling): 45 agent steps checked, mean screenshot/frame correlation 0.99908 at the claimed offset (min 0.99546); median local lag -0.043 s.

## Key actions

| Step | Video time (s) | Action | Screenshot | Frame check |
|---:|---:|---|---|---|
| 5 | 17.274 | Open ORD-2041 order detail — click (344,272) | `screenshot_ep3.webp` | corr 0.999 at claimed time |
| 6 | 19.508 | Enter shipping postal code 97209 — type: `97209` | `screenshot_ep4.webp` | corr 0.999 at claimed time |
| 7 | 22.117 | Save updated shipping address — click (159,318) | `screenshot_ep5.webp` | corr 0.999 at claimed time |
| 10 | 30.905 | Set ORD-2041 status to Ready to ship — click (161,687) | `screenshot_ep8.webp` | corr 0.999 at claimed time |
| 15 | 47.32 | Select in-stock replacement item for ORD-2042 — click (734,633) | `screenshot_ep13.webp` | corr 1.000 at claimed time |
| 18 | 57.418 | Set ORD-2042 status to Ready to ship — click (161,707) | `screenshot_ep16.webp` | corr 0.999 at claimed time |
| 31 | 100.04 | Submit $318 duplicate-charge credit for ORD-2043 — click (152,687) | `screenshot_ep29.webp` | corr 1.000 at claimed time |
| 36 | 118.308 | Cancel ORD-2043 after credit — click (164,687) | `screenshot_ep34.webp` | corr 1.000 at claimed time |
| 43 | 149.267 | Type handoff email body with all order statuses and totals — type: `Handoff summary:
ORD-2041 (Brightwell Studio) - Re` | `screenshot_ep41.webp` | corr 1.000 at claimed time |
| 44 | 152.59 | Send handoff email to ops@harborops.test — click (164,512) | `screenshot_ep42.webp` | corr 1.000 at claimed time |
| 46 | 162.31 † | Confirm task completion (done) — done, mark_task_complete | `screenshot_ep44.webp` | corr 1.000 at claimed time |

† Terminal `done` step recorded after the last captured video fragment; the final video frame matches the final observation screenshot (see Final-frame check above).
Frame check compares the key step's observation screenshot with the published video at the claimed wall-clock offset; where that correlation is below 0.95, the best matching frame within ±5 s is also reported (see `alignment_verification.json` for the full method and statistics).

## Capture provenance

- Study task package: same instruction, `init_state.py`, input files, guard, verifier, expected values, and scoring as the official v3.0.0 task package in this repository (task tree unchanged).
- Recording overlay: a recording-only copy of the task environment added `ffmpeg` and a screen-recorder process to the exact loaded v3.1.0 task image and replaced the keepalive process with the recorder. No task logic, initial state, or verifier behavior was modified.
- Verifier: executed by Harbor in its separate official verifier image against the collected artifacts; see [`verifier/`](verifier/).
- No credentials, temporary logs, or capture-tool debug dumps are included in this directory.
