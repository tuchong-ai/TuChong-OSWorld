# task_05 — Inbox Triage and Archive

Recorded run (success) from the **TuChong-OSWorld v3.2.0** recorded-run dataset. All files in this directory come from a single Harbor trial (`task_05_inbox_triage__j6R4HTF`) and its continuous desktop recording.

## Dataset contents

| Item | Link / value |
|---|---|
| Task definition | [`harbor/tasks/task_05_inbox_triage/task.toml`](../../harbor/tasks/task_05_inbox_triage/task.toml) |
| Instruction | [`instruction.md`](../../harbor/tasks/task_05_inbox_triage/instruction.md) |
| Environment | [`environment/Dockerfile`](../../harbor/tasks/task_05_inbox_triage/environment/Dockerfile) |
| Verifier | [`tests/verify.py`](../../harbor/tasks/task_05_inbox_triage/tests/verify.py) |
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
| Checks passed | 21 / 21 |
| Goal checks passed | 20 / 20 |
| Partial score (diagnostic) | 1.0 |
| Early termination reason | `task_complete` |
| Agent / model | `computer-1` v1.0.0 · `anthropic/deepseek-v4.1-flash` (`anthropic_messages`) |
| Desktop / window | 1280×800 / 1280×800 |
| Run started / finished (UTC) | `2026-12-22T13:09:02.911847Z` / `2026-12-22T13:23:23.067006Z` |
| Trajectory steps / screenshots | 165 / 165 |
| Session ID | `d762c812-2c6b-4aed-a26a-f0905c18d610` |

## Recording

| Property | Value |
|---|---|
| File | [`recording.mp4`](recording.mp4) |
| Duration | 13:58 (838.0 s) |
| Resolution | 1280×800 |
| Frame rate | 15/1 fps |
| Video codec / pixel format | h264 / yuv420p |
| Frames | 12570 |
| Size | 11.9 MB (12493462 bytes) |
| SHA-256 | `84282b192f49fa57bf5fe6ac00704419cbec4e7aafb47c3b9678e2f5ace90db5` |
| Published encoding | transcoded_from_raw_capture_for_repository_size |
| Capture started / ended (UTC) | `2026-12-22T13:09:09.395373Z` / `2026-12-22T13:23:10.055751Z` |
| Final-frame / final-screenshot check | correlation 0.998479, MAE 2.43 → `True` |

The recording is a continuous screen capture of the real Xvfb `:1` desktop via `ffmpeg -f x11grab` (mouse cursor drawn), started when the display appeared during environment initialization (before the agent's first turn) and run until Harbor shut down the task container. It is not a screenshot slideshow or trajectory replay. The raw fragmented capture is retained outside the repository; the published MP4 is derived from it as recorded in `summary.json` and `recording_metadata.json`.

## Trajectory and alignment

- `trajectory.json` is the original Harbor `computer-1` ATIF-v1.8 trajectory for this run (165 steps, 165 WebP observation screenshots, all referenced images present in this directory).
- `alignment.json` maps every trajectory step to wall-clock-derived video offsets (`video_time = step_timestamp − recording_start_epoch`) and brackets each action inside an `action_window_seconds`. Step timestamps are written after action execution and post-action screenshot capture, so action effects fall inside the window before the recorded timestamp; tolerance is stated as ±2 s.
- Frame verification (`alignment_verification.json`, 0.5 s sampling): 159 agent steps checked, mean screenshot/frame correlation 0.97043 at the claimed offset (min 0.26785); median local lag -0.021 s.

## Key actions

| Step | Video time (s) | Action | Screenshot | Frame check |
|---:|---:|---|---|---|
| 12 | 59.662 | Open Inbox folder in Thunar — double_click (237,165) | `screenshot_ep10.webp` | corr 0.268 at claimed time; local match Δ -1.53 s (corr 0.999) |
| 14 | 66.688 | Inspect invoice PDF in Xpdf — click (773,14) | `screenshot_ep12.webp` | corr 1.000 at claimed time |
| 31 | 142.648 | Create Triage root folder — click (748,484) | `screenshot_ep29.webp` | corr 0.995 at claimed time |
| 48 | 217.131 | Finish creating five Triage subfolders — click (748,484) | `screenshot_ep46.webp` | corr 0.996 at claimed time |
| 57 | 257.698 | Rename invoice scan to INVOICE_NORTHWINDPAPER_2025-10-04.pdf — click (744,484) | `screenshot_ep55.webp` | corr 0.997 at claimed time |
| 62 | 278.527 | Rename contract scan to CONTRACT_BLUEHARBORLLC_2025-11-01.pdf — click (744,484) | `screenshot_ep60.webp` | corr 0.997 at claimed time |
| 87 | 387.797 | Move duplicate invoice_draft.pdf to Triage/Duplicates — keypress | `screenshot_ep85.webp` | corr 0.999 at claimed time |
| 98 | 441.147 | Move three report files to Triage/Reports — keypress | `screenshot_ep96.webp` | corr 0.999 at claimed time |
| 108 | 489.098 | Move two image files to Triage/Media — keypress | `screenshot_ep106.webp` | corr 1.000 at claimed time |
| 124 | 564.688 | Create 2025-Q4-reports.zip archive of the 3 reports — click (812,497) | `screenshot_ep122.webp` | corr 0.997 at claimed time |
| 150 | 729.352 | Finish typing sorted triage_report.csv rows — type: `whiteboard_photo.png,Triage/Media/whiteboard_photo` | `screenshot_ep148.webp` | corr 0.999 at claimed time |
| 157 | 778.041 | Save triage_report.csv to Desktop — keypress | `screenshot_ep155.webp` | corr 0.383 at claimed time; local match Δ -4.17 s (corr 0.999) |
| 165 | 840.299 † | Confirm task completion (done) — done, mark_task_complete | `screenshot_ep163.webp` | corr 0.998 at claimed time |

† Terminal `done` step recorded after the last captured video fragment; the final video frame matches the final observation screenshot (see Final-frame check above).
Frame check compares the key step's observation screenshot with the published video at the claimed wall-clock offset; where that correlation is below 0.95, the best matching frame within ±5 s is also reported (see `alignment_verification.json` for the full method and statistics).

## Capture provenance

- Study task package: same instruction, `init_state.py`, input files, guard, verifier, expected values, and scoring as the official v3.0.0 task package in this repository (task tree unchanged).
- Recording overlay: a recording-only copy of the task environment added `ffmpeg` and a screen-recorder process to the exact loaded v3.1.0 task image and replaced the keepalive process with the recorder. No task logic, initial state, or verifier behavior was modified.
- Verifier: executed by Harbor in its separate official verifier image against the collected artifacts; see [`verifier/`](verifier/).
- No credentials, temporary logs, or capture-tool debug dumps are included in this directory.
