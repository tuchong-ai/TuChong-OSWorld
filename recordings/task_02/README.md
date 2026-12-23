# task_02 — Incident Postmortem Finalization

Recorded run (success) from the **TuChong-OSWorld v3.2.0** recorded-run dataset. All files in this directory come from a single Harbor trial (`task_02_incident_postmortem__PTKZ7ym`) and its continuous desktop recording.

## Dataset contents

| Item | Link / value |
|---|---|
| Task definition | [`harbor/tasks/task_02_incident_postmortem/task.toml`](../../harbor/tasks/task_02_incident_postmortem/task.toml) |
| Instruction | [`instruction.md`](../../harbor/tasks/task_02_incident_postmortem/instruction.md) |
| Environment | [`environment/Dockerfile`](../../harbor/tasks/task_02_incident_postmortem/environment/Dockerfile) |
| Verifier | [`tests/verify.py`](../../harbor/tasks/task_02_incident_postmortem/tests/verify.py) |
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
| Checks passed | 70 / 70 |
| Goal checks passed | 70 / 70 |
| Partial score (diagnostic) | 1.0 |
| Early termination reason | `task_complete` |
| Agent / model | `computer-1` v1.0.0 · `anthropic/deepseek-v4.1-flash` (`anthropic_messages`) |
| Desktop / window | 1280×800 / 1280×800 |
| Run started / finished (UTC) | `2026-12-23T01:31:21.863835Z` / `2026-12-23T01:48:27.536548Z` |
| Trajectory steps / screenshots | 141 / 135 |
| Session ID | `1256cbc6-f873-40e3-b6f5-99a0167ddd51` |

## Recording

| Property | Value |
|---|---|
| File | [`recording.mp4`](recording.mp4) |
| Duration | 16:33 (993.0 s) |
| Resolution | 1280×800 |
| Frame rate | 15/1 fps |
| Video codec / pixel format | h264 / yuv420p |
| Frames | 14895 |
| Size | 42.6 MB (44656084 bytes) |
| SHA-256 | `791ff839e4852ea02d3bf94687122d6304ca473bdab803c5e48d5a6ed5338bf9` |
| Published encoding | transcoded_from_raw_capture_for_repository_size |
| Capture started / ended (UTC) | `2026-12-23T01:31:26.130503Z` / `2026-12-23T01:48:01.900526Z` |
| Final-frame / final-screenshot check | correlation 0.999365, MAE 1.7528 → `True` |

The recording is a continuous screen capture of the real Xvfb `:1` desktop via `ffmpeg -f x11grab` (mouse cursor drawn), started when the display appeared during environment initialization (before the agent's first turn) and run until Harbor shut down the task container. It is not a screenshot slideshow or trajectory replay. The raw fragmented capture is retained outside the repository; the published MP4 is derived from it as recorded in `summary.json` and `recording_metadata.json`.

## Trajectory and alignment

- `trajectory.json` is the original Harbor `computer-1` ATIF-v1.8 trajectory for this run (141 steps, 135 WebP observation screenshots, all referenced images present in this directory).
- `alignment.json` maps every trajectory step to wall-clock-derived video offsets (`video_time = step_timestamp − recording_start_epoch`) and brackets each action inside an `action_window_seconds`. Step timestamps are written after action execution and post-action screenshot capture, so action effects fall inside the window before the recorded timestamp; tolerance is stated as ±2 s.
- Frame verification (`alignment_verification.json`, 0.5 s sampling): 134 agent steps checked, mean screenshot/frame correlation 0.99281 at the claimed offset (min 0.58103); median local lag 0.774 s.

## Key actions

| Step | Video time (s) | Action | Screenshot | Frame check |
|---:|---:|---|---|---|
| 16 | 49.745 | Enter full path to raw_notes.txt — type: `/home/oai/Documents/Incident_Review/raw_notes.txt` | `screenshot_ep14.webp` | corr 0.999 at claimed time |
| 34 | 175.908 | Reload clean template.docx after corrupted typing — click (85,43) | `screenshot_ep32.webp` | corr 0.999 at claimed time |
| 56 | 336.79 | Complete document title and Executive Summary — type: `1. Executive Summary` | `screenshot_ep54.webp` | corr 1.000 at claimed time |
| 62 | 368.455 | Enter Severity 1 — type: `Severity: Severity 1` | `screenshot_ep60.webp` | corr 1.000 at claimed time |
| 94 | 593.256 | Enter fifth UTC timeline milestone (09:10 resolved) — type: `- 09:10 UTC - Incident resolved - Priya Nair` | `screenshot_ep92.webp` | corr 1.000 at claimed time |
| 98 | 615.226 | Enter root cause category (Configuration change) — type: `Category: Configuration change` | `screenshot_ep96.webp` | corr 1.000 at claimed time |
| 110 | 715.235 | Enter third agreed action item — type: `- Improve response - Update the customer status-pa` | `screenshot_ep108.webp` | corr 0.999 at claimed time |
| 114 | 745.736 | Save Postmortem_INC-2291.docx — click (924,482) | `screenshot_ep112.webp` | corr 1.000 at claimed time |
| 121 | 807.852 | First export to Postmortem_INC-2291.pdf — click (928,514) | `screenshot_ep119.webp` | corr 0.999 at claimed time |
| 129 | 880.288 | First mark_task_complete (done) — done, mark_task_complete | `screenshot_ep127.webp` | corr 0.999 at claimed time |
| 132 | 909.678 | Remove stray character from final due date — keypress | `screenshot_ep130.webp` | corr 1.000 at claimed time |
| 139 | 978.778 | Confirm overwrite of corrected PDF — click (772,445) | `screenshot_ep137.webp` | corr 1.000 at claimed time |
| 141 | 995.071 † | Final task completion confirmation (done) — done, mark_task_complete | `screenshot_ep139.webp` | corr 0.999 at claimed time |

† Terminal `done` step recorded after the last captured video fragment; the final video frame matches the final observation screenshot (see Final-frame check above).
Frame check compares the key step's observation screenshot with the published video at the claimed wall-clock offset; where that correlation is below 0.95, the best matching frame within ±5 s is also reported (see `alignment_verification.json` for the full method and statistics).

## Capture provenance

- Study task package: same instruction, `init_state.py`, input files, guard, verifier, expected values, and scoring as the official v3.0.0 task package in this repository (task tree unchanged).
- Recording overlay: a recording-only copy of the task environment added `ffmpeg` and a screen-recorder process to the exact loaded v3.1.0 task image and replaced the keepalive process with the recorder. No task logic, initial state, or verifier behavior was modified.
- Verifier: executed by Harbor in its separate official verifier image against the collected artifacts; see [`verifier/`](verifier/).
- No credentials, temporary logs, or capture-tool debug dumps are included in this directory.
