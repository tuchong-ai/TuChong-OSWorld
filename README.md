<div align="center">

# TuChong-OSWorld

**An OSWorld-compatible GUI and computer-use benchmark with executable desktop tasks, guarded environments, and verifiable outcomes**

**面向真实桌面环境的 GUI / Computer-Use 智能体评测基准：任务可执行、环境受保护、结果可验证**

[![Tasks](https://img.shields.io/badge/Public_Release-5_Tasks-3B82F6?style=flat-square)](#task-coverage--任务覆盖)
[![Categories](https://img.shields.io/badge/Applications-Calc_%C2%B7_Writer_%C2%B7_Browser_%C2%B7_OS-10B981?style=flat-square)](#task-coverage--任务覆盖)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-252_Fixed-8B5CF6?style=flat-square)](#quality--evaluation--质量与评测)
[![Trajectories](https://img.shields.io/badge/Trajectories-3_Success_%C2%B7_13_Model_Failure-F59E0B?style=flat-square)](#trajectory-dataset--轨迹数据集)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#reproducibility--可复现性)
[![Recordings](https://img.shields.io/badge/Recordings-5_Full_MP4_Runs-EC4899?style=flat-square)](#recordings)
[![Release](https://img.shields.io/badge/Release-v3.2.0-6B7280?style=flat-square)](https://github.com/tuchong-ai/TuChong-OSWorld/releases/tag/v3.2.0)
[![Access](https://img.shields.io/badge/Access-Public_Release_%C2%B7_Demo_License-EF4444?style=flat-square)](#data-access--数据获取)

<p>
  <a href="#dataset-overview--数据集概览">Overview</a> ·
  <a href="#public-release--公开发布">Public Release</a> ·
  <a href="#task-coverage--任务覆盖">Tasks</a> ·
  <a href="#trajectory-dataset--轨迹数据集">Trajectories</a> ·
  <a href="#recordings">Recordings</a> ·
  <a href="#repository-layout--仓库结构">Layout</a> ·
  <a href="#quick-start--快速上手">Quick Start</a> ·
  <a href="#quality--evaluation--质量与评测">Quality</a> ·
  <a href="#data-access--数据获取">Data Access</a> ·
  <a href="#license--citation--许可与引用">License</a> ·
  <a href="#contact--联系方式">Contact</a>
</p>

</div>

---

## Dataset Overview · 数据集概览

**TuChong-OSWorld** evaluates GUI and computer-use agents on realistic desktop workflows: spreadsheet reconciliation, browser-based business applications, and multi-application desktop file management. Every task ships with a pinned Docker environment, deterministic initial state, a guarded process boundary, and a deterministic fixed-checklist verifier. Tasks are provided in two synchronized formats — a **Harbor-native** package and an **OSWorld-compatible** task JSON with an adapter that runs through the unmodified official OSWorld harness.

**图虫 Tuchong-OSWorld** 面向真实桌面工作流评测 GUI / Computer-Use 智能体：电子表格对账、浏览器业务应用操作、以及多应用桌面文件管理。每个任务都附带版本钉定的 Docker 环境、确定性初始状态、受保护的进程边界与确定性固定检查清单验证器，并同时提供 **Harbor 原生** 与 **OSWorld 兼容** 两种格式（后者通过适配器接入未修改的官方 OSWorld harness）。

This repository hosts the **public release (`v3.2.0`)** of Tuchong-OSWorld 3.0: all **5 tasks** from the acceptance-verified 3.0 release, spanning 4 application categories, with **252 fixed verifier checks** in total, a **historical real-model trajectory dataset** (3 official `reward=1.0` success trajectories and 13 curated model-failure trajectories, v3.1.0), and the **v3.2.0 recorded-run dataset** under [`recordings/`](recordings/README.md) providing a **full-length continuous GUI recording, synchronized trajectory, alignment map, and verifier result for every task** — 4 of 5 recorded runs achieved official `reward=1.0` and 1 completed non-success trial is preserved with full recordings. The public release data is free for non-commercial academic research and evaluation; commercial use and custom dataset services require a separate written license — see [Data Access](#data-access--数据获取).

本仓库发布 **Tuchong-OSWorld 3.0 的正式公开版本（`v3.2.0`）**：包含已验收 3.0 版本的全部 **5 个任务**，覆盖 4 个应用类别，共 **252 项固定验证检查**；同时提供 **历史真实模型轨迹数据集**（3 条官方 `reward=1.0` 成功轨迹与 13 条经过筛选的模型能力失败轨迹，v3.1.0），以及 [`recordings/`](recordings/README.md) 下的 **v3.2.0 录屏数据集**——为每个任务提供**完整连续 GUI 操作录屏、同一执行轮次的同步轨迹、对齐映射与验证器结果**——4/5 条录屏运行取得官方 `reward=1.0`，其余 1 条作为完成的非成功运行如实保留。公开版本数据免费供非商业学术研究与评估使用；商业用途与定制数据服务需另行书面授权，详见 [Data Access · 数据获取](#data-access--数据获取)。

> **Release line.** `v3.2.0` adds full-length continuous GUI recordings and synchronized trajectories for all five tasks under [`recordings/`](recordings/README.md), on top of the v3.1.0 public task packages and historical trajectory dataset. Task content, task packages, verifiers, and scoring logic remain unchanged from the accepted 3.0 artifacts (task packages remain version `3.0.0`); repository layout, packaging metadata, recordings, and recorded-run data were added or updated for this release (see [`CHANGELOG.md`](CHANGELOG.md)).

---

## Public Release · 公开发布

This repository contains the complete five-task public release:

- **What is public:** all five tasks (`task_01`–`task_05`) in both Harbor-native
  and OSWorld-compatible formats, the shared guarded desktop base, initialization
  scripts, Oracle reference solutions, verifiers, expected-value files,
  documentation, and the real-model trajectory dataset under `trajectories/`
  (success and curated model-failure rollouts), plus the v3.2.0 recorded-run dataset
  under [`recordings/`](recordings/README.md) (continuous desktop MP4 recordings,
  synchronized trajectories, alignment maps, verifier results, and artifacts for all five tasks).
- **What is not public:** internal release-audit/validation dossiers, private
  evaluation infrastructure, and custom datasets/services. Commercial use of the
  public data requires a separate written license — see [Data Access](#data-access--数据获取).
- **Nothing was simplified:** task instructions, environments, verifiers,
  expected values, golden fixtures, and scoring logic are unchanged from the
  accepted 3.0 release. Task packages remain version `3.0.0`; `v3.1.0` adds
  public packaging for the remaining two tasks and the trajectory dataset.

本仓库发布完整的五任务公开版本：公开全部 **5 个任务**（Harbor 原生与 OSWorld 兼容双格式）、
共享受保护桌面基础环境、初始化脚本、Oracle 参考解、验证器、期望值文件、文档，以及
`trajectories/` 下的真实模型轨迹数据集（成功轨迹与筛选后的模型失败轨迹）。内部审计/验证
档案、私有评测基础设施及定制数据服务不在本仓库内；商业用途需另行书面授权。公开任务的指令、
环境、验证器、期望值、golden 夹具与判分逻辑均与已验收 3.0 版本一致，未做任何降质。

---

## Task Coverage · 任务覆盖

| Task ID | Task · 任务 | Category · 应用 | Task Type · 类型 | Difficulty¹ | Verifier | Oracle / NOP |
|---|---|---|---|---|---:|---:|
| `task_01` | Vendor Ledger Reconciliation · 供应商账本对账 | `libreoffice_calc` · LibreOffice Calc | spreadsheet reconciliation · 电子表格对账 | L3 | 87 checks | 1.0 / 0.0 |
| `task_02` | Incident Postmortem Finalization · 事故复盘定稿 | `libreoffice_writer` · LibreOffice Writer + Mousepad | policy-based document authoring · 政策驱动的文档撰写 | L3 | 70 checks | 1.0 / 0.0 |
| `task_03` | HarborOps Order Exception Resolution · 异常订单处理 | `chrome` · Chromium + local ERP app | browser ERP exception handling · 浏览器 ERP 异常处理 | L4 | 48 checks | 1.0 / 0.0 |
| `task_04` | Workshop Scheduling · 工作坊日程安排 | `chrome` · Chromium + local ScheduleHub app | calendar constraint scheduling · 日历约束排程 | L4 | 26 checks | 1.0 / 0.0 |
| `task_05` | Inbox Triage and Archive · 收件箱分拣与归档 | `os` · Thunar / Mousepad / Xpdf / Ristretto / File Roller | desktop file triage + archive · 桌面分拣归档 | L3 | 21 checks | 1.0 / 0.0 |

> ¹ Difficulty is a **rubric-based complexity label**, not a multi-model calibrated measurement. Multi-model difficulty calibration has **not** been run; see [Difficulty Calibration](#difficulty-calibration-disclosure--难度校准披露).
>
> ¹ 难度为**基于规则的复杂度标签**，并非多模型校准结果；本版本**未**运行多模型难度校准。

**Task highlights · 任务要点**

- **`task_01` — Vendor Ledger Reconciliation.** Reconcile a 12-row, four-currency ledger in LibreOffice Calc: convert amounts using the FX Rates sheet rounded to two decimals, flag duplicate Vendor + Invoice # combinations, build an alphabetically ordered `Reconciliation` sheet with `TOTAL` and a column chart, save the reviewed workbook and export the entire workbook to PDF while leaving the original unchanged.
- **`task_02` — Incident Postmortem Finalization.** Finalize the INC-2291 postmortem in LibreOffice Writer from raw notes and a policy excerpt: apply the severity rule, complete five UTC timeline milestones, explain the root cause, and fill the three agreed action items with type, action, owner, and due date while excluding unagreed suggestions.
- **`task_03` — HarborOps Order Exception Resolution.** Resolve three blocked orders in the local HarborOps web application using customer notes, inventory records, and billing policy: fix an address, replace an out-of-stock item, cancel a duplicate-charged order with a credit reason, preserve all unrelated records exactly, and send one handoff email listing each order's final status and total.
- **`task_04` — Workshop Scheduling.** Schedule the 90-minute Q1 Launch Readiness Workshop in the local ScheduleHub calendar app using working hours, existing calendars, room equipment, and the ops message video link; remove the temporary hold and create the single valid event with invitations.
- **`task_05` — Inbox Triage and Archive.** Follow a Desktop policy using only GUI applications to classify, rename, and file eight mixed items from the inbox, isolate a byte-identical duplicate, create a zip archive of the reports, and write a sorted CSV manifest — with all applications running under a strict GUI-only process guard.

---

## Dataset Statistics · 数据集统计

| Metric · 指标 | Public Release (this repository) · 公开版本 |
|---|---:|
| Tasks · 任务数 | 5 (`task_01`–`task_05`) |
| Application categories · 应用类别 | 4 (`libreoffice_calc`, `libreoffice_writer`, `chrome` ×2, `os`) |
| Fixed verifier checks · 固定验证检查 | 252 (214 goal / 38 invariant) |
| Estimated GUI actions · 预计 GUI 动作 | 380 |
| Difficulty labels (rubric) · 难度标签（规则标注） | L3 ×3, L4 ×2 |
| Formats · 数据格式 | Harbor-native + OSWorld-compatible |
| Trajectories · 轨迹数量 | 16 historical (v3.1.0: 3 success / 13 model-failure, 2,232 screenshots) + 5 recorded-run trajectories (v3.2.0: 546 steps, 539 screenshots) |
| Recorded runs · 录屏运行 | 5 tasks: 4 success / 1 completed; 2895.0 s total video, 129.2 MB MP4 |
| Verified runtime architecture · 已验证架构 | `linux/arm64` |
| Docker images · 镜像 | 1 base + 5 task images |
| Task package version · 任务包版本 | `3.0.0` (`v3.1.0` public packaging) |
| License · 许可 | Public Demo Dataset License (academic research/evaluation; commercial by written license) |

Per-task metadata, digests, and Oracle/NOP results are in [`INDEX.jsonl`](INDEX.jsonl); the machine-readable bundle manifest is [`bundle.json`](bundle.json).

逐任务元数据、摘要哈希与 Oracle/NOP 结果见 [`INDEX.jsonl`](INDEX.jsonl)；机器可读清单见 [`bundle.json`](bundle.json)。

---


<a id="recordings"></a>
## Recorded Runs & Full Interaction Videos · 录屏与同步轨迹

**v3.2.0** adds a complete recorded GUI execution for each of the five tasks under [`recordings/`](recordings/README.md). Each task provides:

- **Task Definition** — Harbor task package and OSWorld JSON under [`harbor/tasks/`](harbor/tasks/) / [`osworld/`](osworld/);
- **Agent Trajectory** — original Harbor `computer-1` ATIF-v1.8 JSON plus every observation screenshot;
- **Full Interaction Recording** — continuous `recording.mp4` of the real desktop from environment initialization through task end (whether it completed successfully or not);
- **Execution Result** — official verifier `reward.json` / `checks.json`, final answer, collected artifacts, and run summary;
- **Environment Information** — task environment definition plus recorder metadata (start/end UTC, capture parameters).

| Task | Description | Trajectory | Recording | Result |
|---|---|---|---|---|
| `task_01` | Vendor Ledger Reconciliation | [JSON](recordings/task_01/trajectory.json) | [MP4](recordings/task_01/recording.mp4) | Completed · reward 0.00 (86/87) |
| `task_02` | Incident Postmortem Finalization | [JSON](recordings/task_02/trajectory.json) | [MP4](recordings/task_02/recording.mp4) | Success · reward 1.00 (70/70) |
| `task_03` | HarborOps Order Exception Resolution | [JSON](recordings/task_03/trajectory.json) | [MP4](recordings/task_03/recording.mp4) | Success · reward 1.00 (48/48) |
| `task_04` | Workshop Scheduling | [JSON](recordings/task_04/trajectory.json) | [MP4](recordings/task_04/recording.mp4) | Success · reward 1.00 (26/26) |
| `task_05` | Inbox Triage and Archive | [JSON](recordings/task_05/trajectory.json) | [MP4](recordings/task_05/recording.mp4) | Success · reward 1.00 (21/21) |

| Task | Video duration | Resolution | FPS | Codec / pixel format | Size |
|---|---:|---|---:|---|---:|
| `task_01` | 10:06 | 1280×800 | 15/1 | h264 / yuv420p | 20.5 MB |
| `task_02` | 16:33 | 1280×800 | 15/1 | h264 / yuv420p | 42.6 MB |
| `task_03` | 2:41 | 1280×800 | 15/1 | h264 / yuv420p | 20.3 MB |
| `task_04` | 4:57 | 1280×800 | 15/1 | h264 / yuv420p | 33.8 MB |
| `task_05` | 13:58 | 1280×800 | 15/1 | h264 / yuv420p | 11.9 MB |

- **How it was captured:** real-model execution with Harbor 0.27.0 `computer-1` v1.0.0 + `anthropic/deepseek-v4.1-flash` (`anthropic_messages`), desktop 1280×800, one trial at a time; `ffmpeg -f x11grab` continuously captured the actual Xvfb `:1` desktop with mouse cursor drawn, starting before the agent's first turn and running until Harbor stopped the task container. No screenshot slideshows, trajectory replays, or promotional edits.
- **Single-run integrity:** the trajectory, recording, alignment map, verifier result, and artifacts in each `recordings/task_0X/` directory come from the **same Harbor trial**. The raw fragmented capture is retained outside the repository; published MP4s are lossless stream-copy remuxes, or documented one-pass size-cap transcodes from raw (`summary.json` → `video.published_encoding`).
- **Recording-only overlay:** the capture environment adds `ffmpeg` and a screen recorder to the exact v3.1.0 task image; task instruction, initial state, guard, verifier, expected values, and artifacts are unchanged. The verifier ran in its separate official image.
- **Alignment:** `alignment.json` anchors every ATIF step to UTC wall-clock video offsets and brackets each action in an `action_window_seconds`; `alignment_verification.json` independently checks full-frame screenshots against sampled video frames (mean correlation and claimed-time agreement are in [`recordings/README.md`](recordings/README.md)). Terminal `done` steps may fall just after the last flushed fragment; the final video frame is verified against the final observation screenshot.
- **Files:** [`recordings/README.md`](recordings/README.md) · [`recordings/MANIFEST.json`](recordings/MANIFEST.json) · [`docs/RECORDING_FORMAT.md`](docs/RECORDING_FORMAT.md). The v3.1.0 historical trajectory collection under [`trajectories/`](trajectories/README.md) is preserved unchanged.

> **Result note (`task_01`):** `task_01` is a genuine completed non-success recorded run (reward 0.00, **86/87 checks**). Its only failed check is `pdf_has_transactions_header`: the model exported the PDF with the Transactions header truncated at column J (`Amount (UDuplicate?` instead of `Amount (USD)` / `Duplicate?`). Five recorded retries reproduced the limitation (best 86/87; other attempts 84/87 and 59/87); the packaged run is a best complete recorded attempt. The recording, trajectory, verifier result, and artifacts are from the same Harbor trial; no success is claimed.
>
> **结果说明（`task_01`）**：`task_01` 为真实的已完成但未成功录屏运行（reward 0.00，**86/87 项检查**）。唯一未通过项为 `pdf_has_transactions_header`：模型导出的 PDF 事务表头在 J 列被截断（显示为 `Amount (UDuplicate?`，缺少 `Amount (USD)` / `Duplicate?` 完整表头）。5 次完整录制重试均复现该模型能力限制（最好 86/87，另见 84/87、59/87）；打包样本为其中一次最佳完整录制。录屏、轨迹、验证器结果与产物来自同一次 Harbor trial，不声称成功。

**录屏数据集（v3.2.0）**：`recordings/task_01`–`task_05` 各包含同一次真实 Harbor 执行的完整连续桌面录屏 `recording.mp4`、原始 ATIF 轨迹 `trajectory.json`、动作-视频对齐 `alignment.json`、验证器结果与产物。录屏使用容器内 `ffmpeg -f x11grab` 对真实 Xvfb `:1` 桌面连续采集（1280×800、15 fps、绘制鼠标指针），从环境初始化开始至任务容器关闭，不用截图拼接、不重放轨迹、不做剪辑或水印。每个任务的具体结果、视频参数与对齐校验见 [`recordings/README.md`](recordings/README.md) 与 [`docs/RECORDING_FORMAT.md`](docs/RECORDING_FORMAT.md)。

---

## Trajectory Dataset · 轨迹数据集

The repository includes a historical real-model GUI trajectory dataset under
[`trajectories/`](trajectories/README.md), collected with Harbor's `computer-1`
agent against the five task packages (v3.1.0, preserved unchanged here). The v3.2.0
recorded runs with full-length videos and their synchronized success trajectories
live under [`recordings/`](recordings/README.md).

| Task ID | Success trajectories | Model-failure trajectories | Total |
|---|---:|---:|---:|
| `task_01` | 0 | 6 | 6 |
| `task_02` | 0 | 3 | 3 |
| `task_03` | 1 | 0 | 1 |
| `task_04` | 1 | 0 | 1 |
| `task_05` | 1 | 4 | 5 |
| **Total** | **3** | **13** | **16** |

- **Success Trajectory** — a completed rollout with official score
  `reward=1.0` (every fixed verifier check passed).
- **Failure Trajectory** — a completed rollout with a valid grading result
  (`reward_valid=true`, no environment exception) and `reward<1.0` attributable
  to model output/actions. Environment/tooling failures, aborted runs, and
  verifier false-negative cases are excluded.
- Each task directory follows `trajectories/task_0X/` with `success/` and
  `failed/<attempt_label>/` subdirectories; every attempt contains
  `trajectory.json` (ATIF JSON), WebP screenshots, `verifier/`, `artifacts/`,
  `final_answer.txt`, and `summary.json`; recorded failure attempts also contain
  `episodes/` prompt/response logs. Each OSWorld task JSON's `trajectory` field
  points to the matching `trajectories/task_0X` directory.
- Machine-readable counts, paths, and per-file hashes are in
  [`trajectories/MANIFEST.json`](trajectories/MANIFEST.json); field-level
  format and parsing examples are in
  [`docs/TRAJECTORY_FORMAT.md`](docs/TRAJECTORY_FORMAT.md) and
  [`trajectories/README.md`](trajectories/README.md).

**轨迹数据**：本仓库包含 5 个任务的成功与模型失败轨迹（共计 3 条成功、13 条模型失败、16 条轨迹）。
成功轨迹为官方 `reward=1.0` 的完整 rollout；失败轨迹均为评分有效且由模型自身行为导致 `reward<1.0`
的尝试（不包含环境/工具故障、中止运行或验证器误判）。数据按 `trajectories/task_0X/{success,failed}`
组织，具体目录、字段与读取示例见 [`trajectories/README.md`](trajectories/README.md) 与
[`docs/TRAJECTORY_FORMAT.md`](docs/TRAJECTORY_FORMAT.md)。

---

## Repository Layout · 仓库结构

```text
TuChong-OSWorld/
├── README.md                     # This file · 本文件
├── README.zh-CN.md               # Chinese README · 中文说明
├── LICENSE                       # Demo dataset license · 样例数据许可
├── NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # Citation metadata · 引用元数据
├── DATA_CARD.md                  # Data card (canonical, EN) · 数据卡（英文原版）
├── DATA_CARD.zh-CN.md            # Data card (Chinese) · 数据卡中文译本
├── INDEX.jsonl                   # Task index (5 entries) · 任务索引
├── bundle.json                   # Machine-readable bundle manifest · 数据包清单
├── CHECKSUMS.sha256              # SHA-256 checksums · 校验和
├── CHANGELOG.md
├── assets/                       # Repository assets · 仓库资源
├── tools/
│   └── verify_dataset.py         # Integrity verification (tasks + trajectories) · 完整性校验
├── docs/
│   ├── TASK_FORMAT.md            # Task package format · 任务格式
│   ├── HARBOR_FORMAT.md          # Harbor-native format · Harbor 格式
│   ├── OSWORLD_FORMAT.md         # OSWorld-compatible format · OSWorld 兼容格式
│   ├── TRAJECTORY_FORMAT.md      # Trajectory dataset format + usage · 轨迹格式与使用
│   ├── RECORDING_FORMAT.md       # Recorded-run video/alignment format + usage · 录屏与对齐格式
│   ├── SECURITY_MODEL.md         # Guard and trust boundary · 安全模型
│   ├── VERIFIER_SPEC.md          # Fixed-check verifier spec · 验证器规格
│   ├── ENVIRONMENT_BUILD.md      # Images, build contract, architecture · 环境构建
│   ├── DIFFICULTY_CALIBRATION.md # Calibration status and design · 难度校准
│   └── KNOWN_LIMITATIONS.md      # Disclosures · 已知局限
├── images/
│   ├── images.jsonl              # Image manifest · 镜像清单
│   └── README.md
├── trajectories/                 # v3.1.0 historical real-model GUI trajectories · 历史真实模型轨迹
│   ├── README.md
│   ├── MANIFEST.json             # Counts, paths, per-file hashes · 数量/路径/哈希
│   └── task_01/ … task_05/       # Per-task success/ and failed/ attempt directories
├── recordings/                   # v3.2.0 recorded runs: videos + synchronized trajectories
│   ├── README.md
│   ├── MANIFEST.json             # Counts, video params, per-file hashes · 数量/参数/哈希
│   └── task_01/ … task_05/       # recording.mp4, trajectory.json, alignment.json, summary.json, verifier/, artifacts/
├── harbor/                       # Harbor-native package · Harbor 原生包
│   ├── build.sh                  # Build base + five task images · 构建脚本
│   ├── dataset.toml              # Dataset manifest with task tree digests
│   ├── common/                   # Shared guarded desktop base · 共享基础环境
│   └── tasks/
│       ├── task_01_vendor_reconciliation/
│       ├── task_02_incident_postmortem/
│       ├── task_03_order_exceptions/
│       ├── task_04_workshop_scheduling/
│       └── task_05_inbox_triage/
└── osworld/                      # OSWorld-compatible package · OSWorld 兼容包
    ├── README.md
    ├── task_index.json / task_images.json
    ├── evaluation_examples/      # Task JSONs + UUID lists · 任务 JSON
    └── adapter/                  # Docker provider + strict/compat bridge · 适配器
```

The prebuilt Docker image archive is **not** committed to Git (too large); it is published as a GitHub Release asset — see [Quick Start](#quick-start--快速上手).

预构建 Docker 镜像归档超出 Git 仓库体积限制，作为 GitHub Release 资产发布，详见 [Quick Start](#quick-start--快速上手)。

---

## Quick Start · 快速上手

**Requirements · 环境要求**

- Docker Engine on **`linux/arm64`** (the verified architecture; native x86_64 is NOT CERTIFIED), ~6 GB free disk.
- [Harbor](https://github.com/harbor-framework/harbor) `0.27.0` for Harbor-native runs.
- Python ≥ 3.11 for `tools/verify_dataset.py`.
- `git`, `curl` or `gh`, and `zstd` for downloading/loading the image archive.
- For the OSWorld-compatible format: an unmodified OSWorld checkout at commit `824274da89357f35f0be3d2dcb5c1f568c0ebf80` and its Python dependencies.
- The verifier image (`python:3.12-slim` + pinned `openpyxl`/`pypdf`/`python-docx`) is built on first verifier use and needs PyPI access (or a prebuilt/cached image).

**Release assets · Release 资产** (`v3.1.0`)

| Asset | Size | SHA-256 |
|---|---|---|
| `TuChong-OSWorld-v3.1.0-images-arm64.tar.zst` — prebuilt arm64 images (base + 5 tasks) | 815,041,051 bytes (~777 MiB) | `442ce7e8fd33c02b4b1eb23a396255d7464dec41728ba2d468e526434da95a20` |
| `TuChong-OSWorld-v3.1.0.tar.zst` — one-shot repository + images | see Release notes | see Release notes |

```bash
# 1) Clone this repository · 克隆仓库
git clone https://github.com/tuchong-ai/TuChong-OSWorld.git
cd TuChong-OSWorld

# 2) Download the prebuilt arm64 image archive into images/ · 下载预构建镜像包
gh release download v3.1.0 \
  -R tuchong-ai/TuChong-OSWorld \
  -O images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst \
  TuChong-OSWorld-v3.1.0-images-arm64.tar.zst
# or · 或
curl -L -o images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-OSWorld/releases/download/v3.1.0/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst

# 3) Verify integrity · 校验完整性
shasum -a 256 -c CHECKSUMS.sha256        # checksummed payloads + trajectories OK (image asset downloaded in step 2)
python3 tools/verify_dataset.py .         # task + trajectory structural verification

# 4) Load the six Docker images · 加载六个 Docker 镜像
zstd -d images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar && rm /tmp/tuchong-osworld-images.tar

# Alternative: build from source instead of loading the archive
# 备选：从源码构建（需访问 snapshot.debian.org）
# (cd harbor && bash build.sh)

# 5) Harbor-native reference runs · Harbor 参考运行
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
# Expected: oracle reward 1.0 (87/87 checks), nop reward 0.0 (3/87)
# Repeat for harbor/tasks/task_02_incident_postmortem, task_03_order_exceptions,
# task_04_workshop_scheduling and task_05_inbox_triage

# 6) OSWorld-compatible run through the official harness · 通过官方 OSWorld harness 运行
git clone https://github.com/xlang-ai/OSWorld.git /path/to/OSWorld
(cd /path/to/OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80)
# Install OSWorld's Python dependencies into your environment (see docs/OSWORLD_FORMAT.md)
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
# Expected: result.json status "ok", reward 1.0

# 7) Explore the trajectory dataset · 查看轨迹数据
python3 tools/verify_dataset.py .
ls trajectories/
```

**One-shot archive · 一站式完整包**: `TuChong-OSWorld-v3.1.0.tar.zst` (Release asset) contains this repository at tag `v3.1.0` plus the image archive, so after extraction `shasum -a 256 -c CHECKSUMS.sha256` verifies all 7,202 checksummed files without further downloads. (`README*`, `LICENSE`, `CITATION.cff`, `.gitignore`, `assets/`, and `CHECKSUMS.sha256` itself are excluded from checksum coverage by design; see `tools/verify_dataset.py`.)

**一站式压缩包** `TuChong-OSWorld-v3.1.0.tar.zst`（Release 资产）包含本仓库 `v3.1.0` 全部内容及镜像归档，解压后开箱即可通过 `CHECKSUMS.sha256` 校验全部 7,202 个被校验文件。（`README*`、`LICENSE`、`CITATION.cff`、`.gitignore`、`assets/` 与 `CHECKSUMS.sha256` 自身按设计不纳入校验覆盖范围，详见 `tools/verify_dataset.py`。）

---

## Task Format · 任务格式

Each task is a self-contained package under `harbor/tasks/<dir>/`:

| Path | Role |
|---|---|
| `instruction.md` | Exact agent-facing prompt (identical to the OSWorld JSON `instruction`). |
| `task.toml` | Harbor config: task name/version, category, difficulty label, artifacts, timeouts, image, resources, `network_mode = "no-network"`. |
| `task_spec.md` | Goal, required outcomes, expected values, verifier overview. |
| `environment/Dockerfile` | Task image built on `osworld-v3-base:1.0.0` with a fixed Debian snapshot. |
| `environment/init_state.py` | Root-run deterministic initial-state generator (fixtures, app state, files). |
| `environment/entrypoint.sh` | Starts the guarded desktop session and task application. |
| `solution/solve.sh` | Programmatic Oracle reference solution (trusted; real GUI rollouts are under `trajectories/`). |
| `tests/verify.py` | Fixed-checklist verifier; `reward = 1.0` iff all checks pass. |
| `tests/expected.json` | Expected facts / values used by the verifier. |
| `tests/golden/` | Byte-exact golden fixtures (`task_05`). |
| `tests/test.sh`, `tests/Dockerfile` | Harbor separate verifier runner and pinned verifier image. |

Artifacts are collected from absolute paths declared in `task.toml[artifacts]`
and verified by the separate verifier environment. Full details and digests:
[`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) and [`INDEX.jsonl`](INDEX.jsonl).

---

## Harbor Format · Harbor 格式

The `harbor/` directory is a Harbor-native dataset:

```bash
cd harbor && bash build.sh        # build base + five task images (or docker load the Release archive)
cd ..
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
```

- Task schema `1.4`; tested with Harbor `0.27.0`.
- `[verifier] environment_mode = "separate"` — the verifier runs in a fresh container built from `tests/Dockerfile` against collected artifacts.
- `[environment].docker_image` points at the prebuilt task image tags; Harbor uses locally present images. Build them with `harbor/build.sh` or load the Release archive first.
- `harbor/dataset.toml` lists all five tasks and task-tree digests.

See [`harbor/README.md`](harbor/README.md) and [`docs/HARBOR_FORMAT.md`](docs/HARBOR_FORMAT.md).

---

## OSWorld-Compatible Format · OSWorld 兼容格式

The `osworld/` directory provides standard OSWorld task JSONs, flat UUID lists, a Docker provider, artifact getter, verifier metric, and an adapter for the **unmodified official OSWorld harness** at commit `824274da89357f35f0be3d2dcb5c1f568c0ebf80`:

```bash
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
```

Key boundaries:

- **Strict mode (default):** model actions are limited to guarded Python `pyautogui` commands (`/execute` with `["python","-c",code]`, `/run_python`); bash/shell/non-Python requests return HTTP 403.
- **Compat mode (`OSWORLD_ADAPTER_ALLOW_BASH=1`):** required by official bash-capable OSWorld agents; explicitly **not GUI-only** — do not mix with strict GUI-only results.
- **Docker provider, not VM snapshot:** task JSON `snapshot` fields are legacy metadata; reset starts a fresh container.
- **Runner:** use `osworld/adapter/run_task.py` or `from adapter.install import install`; stock upstream `run.py` does not consume the flat task layout used here directly.
- **Scores match Harbor:** the same `tests/verify.py` runs via the `osw_task_verifier` metric, with identical reward and check counts.
- **Trajectory link:** each task JSON `trajectory` field points to `trajectories/task_0X`; see [`docs/TRAJECTORY_FORMAT.md`](docs/TRAJECTORY_FORMAT.md).

See [`osworld/README.md`](osworld/README.md) and [`docs/OSWORLD_FORMAT.md`](docs/OSWORLD_FORMAT.md).

---

## Quality & Evaluation · 质量与评测

| Gate · 门禁 | Result · 结果 |
|---|---|
| Fixed-checklist verifiers | 252 checks across 5 tasks (87 / 70 / 48 / 26 / 21); reward 1.0 iff all pass; fail-closed on missing/corrupt artifacts |
| Harbor Oracle / NOP | 5/5 Oracle = 1.0 (all checks), 5/5 NOP = 0.0 |
| Official OSWorld `DesktopEnv` Oracle / NOP | 5/5 Oracle = 1.0, 5/5 NOP = 0.0; identical rewards/check counts to Harbor |
| Dual-format consistency | Task count, UUIDs, instructions, images, verifiers, artifacts, and scores match across formats |
| Verifier mutation matrix | 104/104 independent cases PASS across the five tasks (18/25/29/16/16; Oracle, NOP, positive/negative mutation, contradiction, negation, duplicate, missing, extra, adversarial corrupt input, regression) |
| Process guard security | Guard matrix 14/14 PASS — startup-hook isolation, loader/procfs aliases, TOCTOU, syscall denials, dispatcher peer auth, D-Bus activation block |
| GUI / PyAutoGUI behavior | 12/12 PASS — real X11 state changes through the strict adapter and shim |
| Trajectory dataset integrity | 3 success + 13 model-failure trajectories; counts/paths/checks match, all ATIF trajectories parse, all 2,216 observation screenshot references resolve (2,232 WebP screenshots including 16 initial screenshots); enforced by `tools/verify_dataset.py` |
| Dataset integrity | `tools/verify_dataset.py` ALL PASS; `CHECKSUMS.sha256` covers all 7,202 checksummed payload files and the image archive (metadata docs excluded by design) |
| Security / license scan | No credentials, host paths, or internal URLs; third-party runtime and agent notices are in `THIRD_PARTY_NOTICES.md` |

**Verifier design.** Every check is named and independent; expected values are stored in `tests/expected.json` and golden fixtures. The verifier never trusts task input blindly: it parses workbook/PDF/DOCX/state/archive contents structurally, applies semantic rules where required (for example affirmative duplicate-charge reason and email negation/contradiction handling in `task_03`), and rejects duplicates, extra rows/columns/records, missing items, cross-file inconsistencies, and modified collateral state.

**Process guard.** Task applications run as `oai` under `harbor/common/desktop_guard.py`: Landlock filesystem/execute/TCP rules, seccomp `SECCOMP_RET_TRACE` exec mediation with a ptrace supervisor and tracee-view `openat2` inode resolution, per-app profiles, and isolated Python startup (`-I -S -B`). `task_05` runs with a strict GUI-only boundary including a native archive-plugin helper and peer-authenticated dispatcher. See [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md).

Full verifier specification: [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md). Full methodology and disclosures: [`DATA_CARD.md`](DATA_CARD.md).

---

## Reproducibility · 可复现性

- **Pinned bases:** `debian:bookworm-slim@sha256:e67eeead...` (task images) and `python:3.12-slim@sha256:5b5fe8...` (verifier images); fixed Debian snapshot `20261215T000000Z`; pinned verifier packages (`openpyxl==3.1.5`, `pypdf==5.1.0`, `python-docx==1.1.2`).
- **Deterministic initial state:** root-run `init_state.py` scripts generate fixtures with fixed zip timestamps and metadata.
- **Pinned images:** prebuilt arm64 images are distributed as a Release asset with SHA-256 recorded in `CHECKSUMS.sha256`; `images/images.jsonl` records image IDs and sizes.
- **Digests:** `INDEX.jsonl` records instruction, environment-tree, verifier, and expected-value SHA-256 hashes; `harbor/dataset.toml` records task-tree digests; `trajectories/MANIFEST.json` records per-file trajectory hashes.
- **Self-check:** `python3 tools/verify_dataset.py .` verifies the bundle, index, task/OSWorld consistency, digests, trajectory dataset, and checksums.
- **Reference runs:** Oracle 1.0 / NOP 0.0 on both Harbor and official OSWorld `DesktopEnv` for all five tasks, with identical check counts.
- **Architecture:** runtime verification was performed on native `linux/arm64`. Native `x86_64` guarded runtime is **NOT CERTIFIED** — see [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md).
- **Trajectory provenance:** real-model trajectories were collected with Harbor `0.27.0`, agent `computer-1` v1.0.0, model `anthropic/deepseek-v4.1-flash` (`anthropic_messages`), 1280×800 screenshots, temperature 0.7, and no explicit `reasoning_effort`/thinking budget; see [`trajectories/README.md`](trajectories/README.md).

---

## Data Access · 数据获取

The public release data in this repository — all five task packages and the
trajectory dataset — is **free for non-commercial academic research and
evaluation** under the repository [`LICENSE`](LICENSE). Commercial use,
internal business evaluation, redistribution, and custom dataset services
require a separate written license from Tuchong AI Lab.

本仓库公开版本数据（全部五个任务包与轨迹数据集）按仓库 [`LICENSE`](LICENSE) 免费供**非商业学术研究与评估**使用；商业用途、企业内部评测、再分发与定制数据服务需另行取得图虫 AI 实验室的书面授权。

| Tier · 数据层级 | Academic Research · 学术研究 | Commercial Use · 商业用途 |
|---|---|---|
| **Public Release** · 公开版本 | Free download under the repository LICENSE · 按许可免费下载 | Contact us for a commercial license · 联系获取商业授权 |
| **Custom Dataset / Services** · 定制数据与服务 | Separate quote · 单独沟通 | Separate commercial quote · 定制商业报价 |

**Commercial and custom services · 商业与定制服务**

- Commercial licensing for the public task packages and trajectory dataset.
- Custom task authoring, additional application scenarios, private evaluation
  environments, and adaptation to customer agent harnesses.
- Public release data includes all five tasks and trajectories; internal
  audit/validation dossiers and custom datasets are not included in this repository.

**To apply · 申请方式**: email your name, institution, role, intended use
(academic / commercial), and target dataset. The team will reply with license
terms and pricing. See [Contact](#contact--联系方式).

---

## Difficulty Calibration Disclosure · 难度校准披露

**Multi-model difficulty calibration: NOT RUN / NOT VERIFIED.**

The L3/L4 labels in this repository are **rubric-based complexity labels** derived from instructions, step counts, constraints, and verifier structure. The trajectory collection is a single-model exploratory rollout set, not a multi-model calibration campaign. No multi-model evaluation campaign was run for this release. Do not use these labels for leaderboard ranking or claims of calibrated difficulty. The calibration design (model tiers, strict vs compat separation, attempts, metrics, ceiling-effect checks) is documented in [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md).

**多模型难度校准：未运行 / 未验证。** L3/L4 为基于规则的复杂度标签，不应作为排行榜或多模型排名依据。

---

## License & Citation · 许可与引用

- Public release data in this repository is licensed for **non-commercial
  academic research and evaluation** — free to use, **no redistribution or
  re-release**, **citation required**; commercial use requires a written
  license. See [`LICENSE`](LICENSE).
- 公开版本数据仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- Task content, verifiers, adapters, guard, and documentation are proprietary works of Tuchong AI Lab. Third-party runtime software (Debian packages, LibreOffice, Chromium, XFCE, Thunar, Mousepad, Xpdf, Ristretto, File Roller, p7zip, zip/unzip, Python libraries) remains under its own licenses — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- 任务内容、验证器、适配器、进程守卫与文档为图虫 AI 实验室专有；第三方运行时软件保留其各自许可，详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- The upstream OSWorld harness is external Apache-2.0 software and is not vendored in this repository.

If this dataset supports your research, please cite:

```bibtex
@misc{tuchong-osworld-2026,
  author       = {Tuchong AI Lab},
  title        = {TuChong-OSWorld v3.1.0: Public Release (All Five Tasks + Real-Model Trajectories)},
  year         = {2026},
  howpublished = {\url{https://github.com/tuchong-ai/TuChong-OSWorld}},
  note         = {Public release v3.1.0: 5 OSWorld-compatible GUI tasks with guarded Harbor-native packages, OSWorld task JSONs, deterministic verifiers, reproducible reference runs, and a trajectory dataset with 3 success and 13 model-failure rollouts}
}
```

---

## Contact · 联系方式

| Channel · 渠道 | Contact · 联系方式 |
|---|---|
| 📧 **Email · 邮箱** | <a href="mailto:&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;">&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;</a> |
| 🌐 **AIGC Data Platform · 数据平台** | [stock.tuchong.com/landing-page/aigc](https://stock.tuchong.com/landing-page/aigc?source=tc_pc_home) |
| 🏢 **Organization · 组织** | [github.com/tuchong-ai](https://github.com/tuchong-ai) |

Organizations requiring larger-scale task datasets, additional application scenarios, customized benchmark environments, or commercial licensing can contact Tuchong AI Lab.

如果需要更大规模的任务数据、更多应用场景、定制化 Benchmark 环境或完整数据集商业授权，可联系图虫 AI 实验室。

---

<div align="center">

**TuChong-OSWorld v3.1.0** — Realistic desktop workflows for GUI and computer-use agents, with guarded environments, verifiable outcomes, and real-model trajectories

**面向 GUI / Computer-Use 智能体的真实桌面任务：环境受保护、结果可验证**

</div>
