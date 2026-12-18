# Trajectory Dataset Format

This document describes the real-model GUI trajectory dataset shipped under
[`trajectories/`](../trajectories/README.md) of Tuchong-OSWorld.

## Definitions

| Label | Definition |
|---|---|
| **Success** | A completed trial with official score `reward = 1.0`, meaning every fixed verifier check passed (`checks_passed == checks_total`). Stored under `trajectories/task_0X/success/`. |
| **Failure** | A completed trial with a valid grading result (`reward_valid = true`, no environment exception) and `reward < 1.0` caused by the model's own output or actions. Stored under `trajectories/task_0X/failed/<attempt_label>/`. Environment/tooling failures, aborted runs, and verifier false-negative cases are excluded. |

Per-task counts are in [`trajectories/README.md`](../trajectories/README.md),
[`trajectories/MANIFEST.json`](../trajectories/MANIFEST.json), and each task
entry in [`INDEX.jsonl`](../INDEX.jsonl). The task ID matches the Harbor task
package and OSWorld task JSON; each OSWorld task JSON `trajectory` field points
to `trajectories/task_0X`.

## Attempt directory layout

```text
trajectories/task_0X/
├── success/                              # present when an official reward=1.0 rollout exists
│   ├── trajectory.json
│   ├── screenshot_*.webp
│   ├── verifier/{checks.json,reward.json,test-stdout.txt}
│   ├── artifacts/...
│   ├── final_answer.txt
│   └── summary.json
└── failed/
    └── attempt_NN_<failure_label>/
        ├── trajectory.json
        ├── screenshot_*.webp
        ├── episodes/episode-*/{prompt.txt,response.txt}
        ├── verifier/{checks.json,reward.json,test-stdout.txt}
        ├── artifacts/...
        ├── final_answer.txt
        └── summary.json
```

Success attempts omit `episodes/`; the `episodes/episode-*/` prompt/response
logs are included with the recorded failure attempts.

### `trajectory.json` (ATIF)

The canonical trajectory file is a JSON object emitted by Harbor's
`computer-1` agent. Top-level fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | ATIF schema version (for example `ATIF-v1.8`). |
| `session_id` | string | Harbor agent session identifier. |
| `agent` | object | `{name, version, model_name}` for the agent that produced the trajectory. |
| `steps` | array | Ordered conversation/action steps. |
| `final_metrics` | object | Aggregate token/usage metrics reported by the agent. |

Agent steps include `step_id`, `timestamp`, `source` (`agent`), `model_name`,
`message`, `reasoning_content`, `tool_calls`, `observation`, and `metrics`.
`tool_calls` contains one or more `computer_action` calls with `arguments`
matching the GUI action schema (`click`, `type`, `keypress`, `scroll`, `drag`,
`zoom`, `wait`, `done`, etc.). The initial/user step contains the agent-facing
instruction in `message`.

Observation content is a list that may contain text and image parts. Image parts
use paths relative to the directory containing `trajectory.json`:

```json
{
  "type": "image",
  "source": {
    "media_type": "image/webp",
    "path": "screenshot_ep12.webp"
  }
}
```

All packaged screenshots are real WebP files located next to the corresponding
`trajectory.json`; no external image download is needed.

### `summary.json`

Each attempt directory contains a compact normalized summary. Common fields:
`task_id`, `record_type` (`success` or `failure`), `model`, `agent`, `reward`,
`checks_passed`, `checks_total`, `goal_checks_passed`, `goal_checks_total`,
`partial_score`, `early_termination_reason`, `trajectory_steps`,
`screenshot_count`, `trajectory_sha256`, `started_at`, `finished_at`.
Failure records add `failure_class`, `failure_subtype`, `failure_label`,
`failure_description`, and `failed_checks_preview`.

### Verifier and artifacts

`verifier/checks.json` lists every fixed verifier check with its pass/fail
outcome and detail; `verifier/reward.json` is the summary; `test-stdout.txt` is
the verifier process output. `artifacts/` contains the task artifacts collected
by Harbor (for example reviewed workbooks/PDFs, DOCX/PDF, application state, or
the triage directory/archive/CSV). `episodes/` preserves the raw per-episode
prompt and response text for debugging failed attempts.

## Manifest and integrity

`trajectories/MANIFEST.json` contains:

- `runner`: Harbor/agent/model/sampling metadata;
- `definition`: success/failure definitions;
- `task_summary`: per-task trajectory directory, counts, and paths;
- `success_runs` and `failed_runs`: one record per attempt with path, reward,
  check counts, trajectory step count, screenshot count, trajectory SHA-256,
  timestamps, and failure metadata where applicable;
- `counts`: task, success, failure, total, and screenshot counts;
- `files`: relative path, byte size, and SHA-256 for every file under
  `trajectories/` except `MANIFEST.json` itself.

Verify the whole repository (including trajectories) with:

```bash
shasum -a 256 -c CHECKSUMS.sha256
python3 tools/verify_dataset.py .
```

`CHECKSUMS.sha256` covers 7,202 checksummed data payload files including
`trajectories/`; `README*`, `LICENSE`, `CITATION.cff`, `.gitignore`, `assets/`,
and `CHECKSUMS.sha256` itself are excluded by design. If the Release image
archive has not been downloaded into `images/`, `shasum` reports that single
asset as unreadable while `tools/verify_dataset.py` skips it.

`tools/verify_dataset.py` checks manifest consistency, task-to-directory links,
trajectory counts, JSON validity, screenshot path resolution, and absence of
local-path/credential residue.

## Relationship to task, environment, and verifier files

- Task ID, category, UUID, instruction hashes, environment digests, verifier
  hashes, and expected-value hashes are recorded in root `INDEX.jsonl`.
- Harbor task packages are under `harbor/tasks/<harbor_task_id>/`; the shared
  base runtime is `harbor/common/`. OSWorld-compatible task JSONs are under
  `osworld/evaluation_examples/examples/<category>/task_0X.json`, and their
  `evaluator.options.task_dir` points at the corresponding Harbor task.
- The trajectory model `agent`, `model_name`, `reward`, and `checks_*` values in
  each `summary.json` identify the producing agent and the verifier outcome.
  Trajectories are training/evaluation data; they do not replace the task
  packages or verifiers.

## Usage example

```python
import json
from pathlib import Path

repo = Path(".")
manifest = json.loads((repo / "trajectories/MANIFEST.json").read_text())
assert manifest["counts"]["tasks"] == 5

for entry in manifest["success_runs"] + manifest["failed_runs"]:
    attempt_dir = repo / "trajectories" / entry["path"]
    trajectory = json.loads((attempt_dir / "trajectory.json").read_text())
    assert trajectory["steps"]
    # Resolve every referenced screenshot relative to the attempt directory.
    for step in trajectory["steps"]:
        for result in (step.get("observation") or {}).get("results", []):
            content = result.get("content")
            if isinstance(content, list):
                for item in content:
                    if item.get("type") == "image":
                        assert (attempt_dir / item["source"]["path"]).is_file()
```

To inspect only failure examples for one task:

```python
import json
from pathlib import Path

root = Path("trajectories")
manifest = json.loads((root / "MANIFEST.json").read_text())
for run in manifest["failed_runs"]:
    if run["task_id"] == "task_05":
        print(run["path"], run["failure_subtype"], run["checks_passed"], run["checks_total"])
```
