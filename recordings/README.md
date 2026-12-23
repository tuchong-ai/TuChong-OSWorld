# Recorded Runs — Full GUI Interaction Videos & Synchronized Trajectories

TuChong-OSWorld **v3.2.0** adds a complete, continuously recorded GUI run for each of the five tasks. Every task directory (`task_01`–`task_05`) contains the task-linked ATIF trajectory, the full interaction recording (`recording.mp4`), the action-to-video alignment map (`alignment.json`), the verifier result, collected artifacts, and a summary for **one and the same Harbor execution**.

## Dataset contents

Each task provides all five elements:

| Element | Location for `task_0X` |
|---|---|
| **Task Definition** | [`harbor/tasks/`](../harbor/tasks/) (instruction, `task_spec.md`, `task.toml`) and [`osworld/`](../osworld/) OSWorld JSON |
| **Agent Trajectory** | `recordings/task_0X/trajectory.json` (original ATIF-v1.8 JSON) + `screenshot_*.webp` observations |
| **Full Interaction Recording** | `recordings/task_0X/recording.mp4` (continuous 1280×800 H.264 MP4) |
| **Execution Result** | `recordings/task_0X/verifier/reward.json`, `verifier/checks.json`, `summary.json` |
| **Environment Information** | `harbor/tasks/task_0X_*/environment/` + `recordings/task_0X/recording_metadata.json` |

## Tasks

| Task | Description | Trajectory | Recording | Result |
|---|---|---|---|---|
| [`task_01`](task_01/README.md) | Vendor Ledger Reconciliation | [JSON](task_01/trajectory.json) | [MP4](task_01/recording.mp4) | reward 0.00 (86/87 checks) |
| [`task_02`](task_02/README.md) | Incident Postmortem Finalization | [JSON](task_02/trajectory.json) | [MP4](task_02/recording.mp4) | reward 1.00 (70/70 checks) |
| [`task_03`](task_03/README.md) | HarborOps Order Exception Resolution | [JSON](task_03/trajectory.json) | [MP4](task_03/recording.mp4) | reward 1.00 (48/48 checks) |
| [`task_04`](task_04/README.md) | Workshop Scheduling | [JSON](task_04/trajectory.json) | [MP4](task_04/recording.mp4) | reward 1.00 (26/26 checks) |
| [`task_05`](task_05/README.md) | Inbox Triage and Archive | [JSON](task_05/trajectory.json) | [MP4](task_05/recording.mp4) | reward 1.00 (21/21 checks) |

> **Result note:** 1 of 5 recorded runs completed with a valid but non-1.0 verifier result (task_01: reward 0.00, 86/87 checks; failed check `pdf_has_transactions_header` — model exported PDF with the Transactions header truncated at column J). It is retained honestly as a completed non-success trial with full recording and trajectory; no success is claimed.

## Video parameters

| Task | Duration | Resolution | FPS | Codec / pixel format | Frames | Size | Encoding |
|---|---:|---|---:|---|---:|---:|---|
| `task_01` | 10:06 (606.0 s) | 1280×800 | 15/1 | h264 / yuv420p | 9090 | 20.5 MB | transcoded_from_raw_capture_for_repository_size |
| `task_02` | 16:33 (993.0 s) | 1280×800 | 15/1 | h264 / yuv420p | 14895 | 42.6 MB | transcoded_from_raw_capture_for_repository_size |
| `task_03` | 2:41 (161.0 s) | 1280×800 | 15/1 | h264 / yuv420p | 2415 | 20.3 MB | lossless_stream_copy_remux |
| `task_04` | 4:57 (297.0 s) | 1280×800 | 15/1 | h264 / yuv420p | 4455 | 33.8 MB | lossless_stream_copy_remux |
| `task_05` | 13:58 (838.0 s) | 1280×800 | 15/1 | h264 / yuv420p | 12570 | 11.9 MB | transcoded_from_raw_capture_for_repository_size |

Totals: **5 recordings**, **2895.0 s** of desktop capture, **129.2 MB** of MP4, **546 trajectory steps**, **539 screenshots**.

## How the recordings were captured

- Real-model execution with Harbor 0.27.0 `computer-1` v1.0.0 + `anthropic/deepseek-v4.1-flash` (`anthropic_messages`), desktop 1280×800, one trial at a time.
- `ffmpeg -f x11grab` continuously captured the actual Xvfb `:1` desktop — including mouse cursor, clicks, typing, window/content changes, and initial GUI setup — from display initialization before the agent's first turn until Harbor stopped the task container.
- The recording is **not** a slideshow of screenshots, a trajectory replay, or a highlight edit. The raw fragmented-MP4 capture is flushed continuously and insulated against abrupt container shutdown; it is retained outside the repository, and the published MP4 is derived from it without re-encoding (or with a documented one-pass size-cap transcode; see `summary.json` → `video.published_encoding`).
- Recording-only overlay images add `ffmpeg` and the recorder process to the exact v3.1.0 task images. Task instruction, initial state, process guard, verifier, expected values, and artifacts are unchanged; the verifier ran in its separate official image and produced the reported reward.
- No audio track (the OSWorld desktop tasks are silent). No watermark, subtitles, or promotional packaging was added.

## Trajectory ↔ video alignment

- `alignment.json` records the UTC clock anchor (`recording_metadata.json` start/end), every trajectory step with `video_offset_seconds`, and the bracketed action window for each agent action.
- ATIF step timestamps are written after action execution and post-action screenshot capture; the video frame at the claimed offset matches that observation screenshot. Alignment tolerance is stated as ±2 s; independent frame checks at 0.5 s sampling are reported in each task's `alignment_verification.json` and `summary.json`.
- Final-frame checks confirm the last video frame visually matches the last trajectory observation screenshot (see each task README).

## Verification

| Task | Outcome | Checks | Steps | Video duration | Final-frame corr | Mean claimed-time corr | Min claimed-time corr | Local lag median (s) | Local lag within 1 s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `task_01` | completed_trial | 86/87 | 124 | 606.0 s | 0.999454 | 0.99711 | 0.80138 | 0.439 | 0.4754 |
| `task_02` | success | 70/70 | 141 | 993.0 s | 0.999365 | 0.99281 | 0.58103 | 0.774 | 0.4851 |
| `task_03` | success | 48/48 | 46 | 161.0 s | 0.999523 | 0.99908 | 0.99546 | -0.043 | 0.7111 |
| `task_04` | success | 26/26 | 70 | 297.0 s | 0.996883 | 0.99928 | 0.99572 | 0.414 | 0.5522 |
| `task_05` | success | 21/21 | 165 | 838.0 s | 0.998479 | 0.97043 | 0.26785 | -0.021 | 0.3648 |

## Using the data

```python
import json
from pathlib import Path
rec = Path('recordings')
manifest = json.loads((rec / 'MANIFEST.json').read_text())
for tid, meta in manifest['task_summary'].items():
    traj = json.loads((rec / meta['path'] / 'trajectory.json').read_text())
    align = json.loads((rec / meta['path'] / 'alignment.json').read_text())
    print(tid, meta['reward'], meta['checks_passed'], '/', meta['checks_total'],
          meta['video']['duration_seconds'], 's', len(traj['steps']), 'steps')
```

```bash
# verify the manifest/file list
python3 tools/verify_dataset.py .
# inspect a published recording
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json recordings/task_01/recording.mp4
```

See [`../docs/RECORDING_FORMAT.md`](../docs/RECORDING_FORMAT.md) for the full format, field-level schema, capture method, alignment semantics, and limitations. The v3.1.0 historical trajectory collection remains unchanged under [`../trajectories/`](../trajectories/README.md).
