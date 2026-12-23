# TuChong-OSWorld Trajectory Dataset

Real-model GUI trajectories collected with Harbor's `computer-1` agent against
the five tasks in the Tuchong-OSWorld v3.0.0 task packages. The task definitions,
images, verifiers, and scoring logic are unchanged from the public task packages;
this directory records actual agent rollouts, including both successful attempts
and curated model-behavior failures.

> **v3.2.0 note:** this historical collection is preserved unchanged. The
> v3.2.0 recorded runs (full-length continuous GUI MP4 recordings plus the
> synchronized success trajectory and verifier artifacts from the same trial)
> live under [`../recordings/`](../recordings/README.md).

## Statistics

| Task | Success trajectories | Model-failure trajectories | Total |
|---|---:|---:|---:|
| `task_01` | 0 | 6 | 6 |
| `task_02` | 0 | 3 | 3 |
| `task_03` | 1 | 0 | 1 |
| `task_04` | 1 | 0 | 1 |
| `task_05` | 1 | 4 | 5 |
| **Total** | **3** | **13** | **16** |

- **Success**: completed trial with official score `reward=1.0` (all fixed
  verifier checks passed).
- **Failure**: completed trial with a valid grading result (`reward_valid=true`,
  no environment exception) and score below 1.0 attributable to the model's
  output or actions. Environment/tooling failures, aborted runs, and verifier
  false-negative cases are not included in this dataset.
- The dataset is not task-balanced: model-failure attempts are concentrated in
  `task_01`, `task_02`, and `task_05`, while `task_03` and `task_04` have no
  qualifying model-failure trajectories in this collection.

Failure subtype counts: `incomplete_within_turn_limit` (1),
`model_output_format` (2), `pdf_content_incomplete` (1), `pdf_formatting` (3),
`wrong_document_content` (1), `wrong_document_format` (1),
`wrong_filename_or_extension` (4).

## Layout

Trajectories are organized per task. The task ID matches the Harbor task and
OSWorld task JSON; each OSWorld task JSON's `trajectory` field points to the
corresponding `trajectories/task_0X` directory.

```text
trajectories/
├── README.md
├── MANIFEST.json                         # Machine-readable index + per-file hashes
├── task_01/
│   └── failed/
│       └── attempt_01_model_output_format_turn_limit/
│           ├── trajectory.json
│           ├── screenshot_*.webp
│           ├── episodes/episode-*/       # prompt.txt / response.txt
│           ├── verifier/                 # checks.json, reward.json, ...
│           ├── artifacts/                # produced task files
│           ├── final_answer.txt
│           └── summary.json
├── task_02/failed/...
├── task_03/success/...
├── task_04/success/...
└── task_05/
    ├── success/...
    └── failed/...
```

- `task_0X/success` and `task_0X/failed/<attempt>` are self-contained attempt
  directories. Screenshot paths inside `trajectory.json` are relative to the
  directory containing that `trajectory.json` (for example
  `screenshot_ep12.webp`).
- `MANIFEST.json` records `success_runs`, `failed_runs`, `task_summary`, counts,
  and per-file hashes. Entry `path` values are relative to this `trajectories/`
  directory; `trajectory_file` points to the ATIF JSON.
- The top-level repository `CHECKSUMS.sha256` covers all files in this directory,
  including this README and `MANIFEST.json`.

## Run provenance

- Runner: Harbor **0.27.0**, agent **computer-1 v1.0.0** (Harbor native GUI agent)
- Model: **`anthropic/deepseek-v4.1-flash`**, API format `anthropic_messages`
- Observation: screenshots enabled, desktop/window **1280×800**
- Sampling: temperature **0.7**; no explicit `reasoning_effort` or thinking
  budget (`reasoning_content` is returned by the model endpoint)
- Trajectory schema: ATIF JSON with `schema_version`, `agent`, `steps`, and
  `final_metrics`
- All files are genuine recorded rollouts. No synthetic actions or trajectories
  were inserted.

## Reading and using trajectories

All five tasks and their metadata are indexed in the repository root
[`INDEX.jsonl`](../INDEX.jsonl) and [`bundle.json`](../bundle.json). A minimal
loader for the manifest and a selected success trajectory:

```python
import json
from pathlib import Path

root = Path("trajectories")
manifest = json.loads((root / "MANIFEST.json").read_text())
print(manifest["counts"])
print(manifest["task_summary"]["task_03"])

for run in manifest["success_runs"]:
    trajectory_file = root / run["trajectory_file"]
    trajectory = json.loads(trajectory_file.read_text())
    print(run["task_id"], run["checks_passed"], run["checks_total"], len(trajectory["steps"]))

    for step in trajectory["steps"]:
        if step.get("source") != "agent":
            continue
        calls = step.get("tool_calls") or []
        if calls:
            print("tool call:", calls[0].get("function_name"), calls[0].get("arguments"))
        for result in (step.get("observation") or {}).get("results", []):
            for item in result.get("content", []) if isinstance(result.get("content"), list) else []:
                if item.get("type") == "image":
                    print("screenshot:", trajectory_file.parent / item["source"]["path"])
        break
```

To list failure attempts and read their summaries:

```python
import json
from pathlib import Path

root = Path("trajectories")
manifest = json.loads((root / "MANIFEST.json").read_text())
for run in manifest["failed_runs"]:
    summary = json.loads((root / run["path"] / "summary.json").read_text())
    print(run["task_id"], run["failure_label"], run["failure_subtype"],
          summary["checks_passed"], "/", summary["checks_total"])
```

See [`docs/TRAJECTORY_FORMAT.md`](../docs/TRAJECTORY_FORMAT.md) for field-level
details, screenshot observation format, verifier files, and integrity checks.
