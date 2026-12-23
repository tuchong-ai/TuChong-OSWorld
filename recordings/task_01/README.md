# task_01 — Vendor Ledger Reconciliation

Recorded run (completed_trial) from the **TuChong-OSWorld v3.2.0** recorded-run dataset. All files in this directory come from a single Harbor trial (`task_01_vendor_reconciliation__oWgCCnR`) and its continuous desktop recording.

## Dataset contents

| Item | Link / value |
|---|---|
| Task definition | [`harbor/tasks/task_01_vendor_reconciliation/task.toml`](../../harbor/tasks/task_01_vendor_reconciliation/task.toml) |
| Instruction | [`instruction.md`](../../harbor/tasks/task_01_vendor_reconciliation/instruction.md) |
| Environment | [`environment/Dockerfile`](../../harbor/tasks/task_01_vendor_reconciliation/environment/Dockerfile) |
| Verifier | [`tests/verify.py`](../../harbor/tasks/task_01_vendor_reconciliation/tests/verify.py) |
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
| Outcome | Completed trial (non-success) |
| Reward | 0.0 |
| Checks passed | 86 / 87 |
| Goal checks passed | 83 / 84 |
| Partial score (diagnostic) | 0.9881 |
| Early termination reason | `task_complete` |
| Agent / model | `computer-1` v1.0.0 · `anthropic/deepseek-v4.1-flash` (`anthropic_messages`) |
| Desktop / window | 1280×800 / 1280×800 |
| Run started / finished (UTC) | `2026-12-23T01:50:16.691179Z` / `2026-12-23T02:00:42.895500Z` |
| Trajectory steps / screenshots | 124 / 124 |
| Session ID | `4d9e4f81-b83c-422e-a0a3-cc9a6380ddee` |

> **Result note (completed non-success trial):** this run finished with `early_termination_reason = task_complete` and `reward_valid = true`; 86 of 87 checks passed. The single failed check is `pdf_has_transactions_header`: the model exported the PDF with the Transactions header truncated at column J (`Amount (UDuplicate?` instead of `Amount (USD)` / `Duplicate?`). This is a genuine model-output failure, not an environment, recording, or verifier error; the recording and trajectory are from this exact trial and no success is claimed.

## Recording

| Property | Value |
|---|---|
| File | [`recording.mp4`](recording.mp4) |
| Duration | 10:06 (606.0 s) |
| Resolution | 1280×800 |
| Frame rate | 15/1 fps |
| Video codec / pixel format | h264 / yuv420p |
| Frames | 9090 |
| Size | 20.5 MB (21524068 bytes) |
| SHA-256 | `d85ed36a3278af7c24d942786b7907fe58e6f44a66fb33d4a2f0179c3c42a4c5` |
| Published encoding | transcoded_from_raw_capture_for_repository_size |
| Capture started / ended (UTC) | `2026-12-23T01:50:21.767438Z` / `2026-12-23T02:00:29.836267Z` |
| Final-frame / final-screenshot check | correlation 0.999454, MAE 1.6902 → `True` |

The recording is a continuous screen capture of the real Xvfb `:1` desktop via `ffmpeg -f x11grab` (mouse cursor drawn), started when the display appeared during environment initialization (before the agent's first turn) and run until Harbor shut down the task container. It is not a screenshot slideshow or trajectory replay. The raw fragmented capture is retained outside the repository; the published MP4 is derived from it as recorded in `summary.json` and `recording_metadata.json`.

## Trajectory and alignment

- `trajectory.json` is the original Harbor `computer-1` ATIF-v1.8 trajectory for this run (124 steps, 124 WebP observation screenshots, all referenced images present in this directory).
- `alignment.json` maps every trajectory step to wall-clock-derived video offsets (`video_time = step_timestamp − recording_start_epoch`) and brackets each action inside an `action_window_seconds`. Step timestamps are written after action execution and post-action screenshot capture, so action effects fall inside the window before the recorded timestamp; tolerance is stated as ±2 s.
- Frame verification (`alignment_verification.json`, 0.5 s sampling): 122 agent steps checked, mean screenshot/frame correlation 0.99711 at the claimed offset (min 0.80138); median local lag 0.439 s.

## Key actions

| Step | Video time (s) | Action | Screenshot | Frame check |
|---:|---:|---|---|---|
| 3 | 24.778 | Inspect FX Rates sheet — click (286,762) | `screenshot_ep1.webp` | corr 0.999 at claimed time |
| 8 | 52.519 | Enter Amount (USD) and Duplicate? headers in J1:K1 — type: `Amount (USD)	Duplicate?` | `screenshot_ep6.webp` | corr 1.000 at claimed time |
| 11 | 68.632 | Enter USD conversion and duplicate formulas in J2:K2 — type: `=ROUND(F2*VLOOKUP(G2,'FX Rates'.$A$2:$B$5,2,0),2)	` | `screenshot_ep9.webp` | corr 0.999 at claimed time |
| 34 | 156.816 | Fill corrected duplicate formula down K2:K13 — keypress | `screenshot_ep32.webp` | corr 1.000 at claimed time |
| 44 | 203.533 | Create Reconciliation sheet after Transactions — click (854,535) | `screenshot_ep42.webp` | corr 0.999 at claimed time |
| 72 | 336.154 | Enter Approved USD header — type: `Approved USD` | `screenshot_ep70.webp` | corr 1.000 at claimed time |
| 83 | 390.787 | Complete department totals with TOTAL row — click (70,105) | `screenshot_ep81.webp` | corr 1.000 at claimed time |
| 99 | 470.022 | Launch Chart wizard for A1:B5 — keypress | `screenshot_ep97.webp` | corr 0.801 at claimed time; local match Δ -0.15 s (corr 0.801) |
| 104 | 494.488 | Finalize embedded column chart — click (950,600) | `screenshot_ep102.webp` | corr 1.000 at claimed time |
| 109 | 532.217 | Save Vendor_Ledger_Reviewed.xlsx — click (923,479) | `screenshot_ep107.webp` | corr 0.999 at claimed time |
| 117 | 571.36 | Export entire workbook to Vendor_Ledger_Reviewed.pdf — click (925,510) | `screenshot_ep115.webp` | corr 1.000 at claimed time |
| 124 | 607.811 † | Confirm task completion (done) — done, mark_task_complete | `screenshot_ep122.webp` | corr 0.999 at claimed time |

† Terminal `done` step recorded after the last captured video fragment; the final video frame matches the final observation screenshot (see Final-frame check above).
Frame check compares the key step's observation screenshot with the published video at the claimed wall-clock offset; where that correlation is below 0.95, the best matching frame within ±5 s is also reported (see `alignment_verification.json` for the full method and statistics).

## Capture provenance

- Study task package: same instruction, `init_state.py`, input files, guard, verifier, expected values, and scoring as the official v3.0.0 task package in this repository (task tree unchanged).
- Recording overlay: a recording-only copy of the task environment added `ffmpeg` and a screen-recorder process to the exact loaded v3.1.0 task image and replaced the keepalive process with the recorder. No task logic, initial state, or verifier behavior was modified.
- Verifier: executed by Harbor in its separate official verifier image against the collected artifacts; see [`verifier/`](verifier/).
- No credentials, temporary logs, or capture-tool debug dumps are included in this directory.
