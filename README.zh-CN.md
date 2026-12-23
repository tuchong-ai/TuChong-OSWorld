<div align="center">

# TuChong-OSWorld

**面向真实桌面环境的 GUI / Computer-Use 智能体评测基准：任务可执行、环境受保护、结果可验证**

**An OSWorld-compatible GUI and computer-use benchmark with executable desktop tasks, guarded environments, and verifiable outcomes**

[![Tasks](https://img.shields.io/badge/Public_Release-5_Tasks-3B82F6?style=flat-square)](#任务覆盖--task-coverage)
[![Categories](https://img.shields.io/badge/Applications-Calc_%C2%B7_Writer_%C2%B7_Browser_%C2%B7_OS-10B981?style=flat-square)](#任务覆盖--task-coverage)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-252_Fixed-8B5CF6?style=flat-square)](#质量与评测--quality--evaluation)
[![Trajectories](https://img.shields.io/badge/Trajectories-3_Success_%C2%B7_13_Model_Failure-F59E0B?style=flat-square)](#轨迹数据集--trajectory-dataset)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#可复现性--reproducibility)
[![Recordings](https://img.shields.io/badge/Recordings-5_Full_MP4_Runs-EC4899?style=flat-square)](#recordings)
[![Release](https://img.shields.io/badge/Release-v3.2.0-6B7280?style=flat-square)](https://github.com/tuchong-ai/TuChong-OSWorld/releases/tag/v3.2.0)
[![Access](https://img.shields.io/badge/Access-Public_Release_%C2%B7_Demo_License-EF4444?style=flat-square)](#数据获取--data-access)

<p>
  <a href="#数据集概览--dataset-overview">概览</a> ·
  <a href="#公开发布--public-release">公开发布</a> ·
  <a href="#任务覆盖--task-coverage">任务</a> ·
  <a href="#轨迹数据集--trajectory-dataset">轨迹数据</a> ·
  <a href="#recordings">录屏</a> ·
  <a href="#仓库结构--repository-layout">仓库结构</a> ·
  <a href="#快速上手--quick-start">快速上手</a> ·
  <a href="#质量与评测--quality--evaluation">质量与评测</a> ·
  <a href="#数据获取--data-access">数据获取</a> ·
  <a href="#许可与引用--license--citation">许可与引用</a> ·
  <a href="#联系方式--contact">联系方式</a>
</p>

</div>

> **说明**：本文件是 [`README.md`](README.md) 的中文版本，内容与英文版保持一致；如有出入，以英文版为准。

---

## 数据集概览 · Dataset Overview

**图虫 Tuchong-OSWorld** 面向真实桌面工作流评测 GUI / Computer-Use 智能体：电子表格对账、浏览器业务应用操作、以及多应用桌面文件管理。每个任务都附带版本钉定的 Docker 环境、确定性初始状态、受保护的进程边界与确定性固定检查清单验证器，并同时提供 **Harbor 原生** 与 **OSWorld 兼容** 两种格式（后者通过适配器接入未修改的官方 OSWorld harness）。

本仓库发布 **Tuchong-OSWorld 3.0 的正式公开版本（`v3.2.0`）**：包含已验收 3.0 版本的全部 **5 个任务**，覆盖 4 个应用类别，共 **252 项固定验证检查**；同时提供 **历史真实模型轨迹数据集**（3 条官方 `reward=1.0` 成功轨迹与 13 条经过筛选的模型能力失败轨迹，v3.1.0），以及 [`recordings/`](recordings/README.md) 下的 **v3.2.0 录屏数据集**——为每个任务提供**完整连续 GUI 操作录屏、同一执行轮次的同步轨迹、对齐映射与验证器结果**——4/5 条录屏运行取得官方 `reward=1.0`，其余 1 条作为完成的非成功运行如实保留。公开版本数据免费供非商业学术研究与评估使用；商业用途与定制数据服务需另行书面授权，详见 [数据获取](#数据获取--data-access)。

**This repository hosts the public release (`v3.2.0`) of Tuchong-OSWorld 3.0: all 5 tasks from the acceptance-verified 3.0 release, spanning 4 application categories, with 252 fixed verifier checks in total, a v3.1.0 real-model trajectory dataset (3 success + 13 model-failure) and the v3.2.0 recorded-run dataset (`recordings/`): one full-length continuous GUI recording, synchronized trajectory, alignment map, and verifier result per task (4 of 5 recorded runs achieved official `reward=1.0` and 1 completed non-success trial is preserved with full recordings).**

> **版本说明**：`v3.2.0` 在 v3.1.0 公开任务包与历史轨迹数据集基础上，新增五个任务的完整连续 GUI 操作录屏与同步轨迹（[`recordings/`](recordings/README.md)）。任务内容、任务包、验证器与判分逻辑保持与已验收 3.0 产物一致（任务包版本仍为 `3.0.0`）；目录结构、包装元数据、录屏与录屏运行数据在本版本中新增或更新（见 [`CHANGELOG.md`](CHANGELOG.md)）。

---

## 公开发布 · Public Release

本仓库包含完整的五任务公开版本：

- **公开内容**：全部 5 个任务（`task_01`–`task_05`）的 Harbor 原生与 OSWorld 兼容双格式、共享受保护桌面基础环境、初始化脚本、Oracle 参考解、验证器、期望值文件、文档，`trajectories/` 下的 v3.1.0 真实模型轨迹数据集（成功轨迹与筛选后的模型失败轨迹），以及 `recordings/` 下的 v3.2.0 录屏数据集（连续桌面录屏、同步轨迹、对齐映射、验证器结果与产物）。
- **未公开内容**：内部发布审计/验证档案、私有评测基础设施与定制数据服务；公开数据的商业用途需另行书面授权，详见 [数据获取](#数据获取--data-access)。
- **未做降质**：指令、环境、验证器、期望值、golden 夹具与判分逻辑均与已验收 3.0 版本一致。任务包版本保持 `3.0.0`；`v3.1.0` 新增其余两个任务的公开打包与轨迹数据集。

This repository contains the complete five-task public release: all five tasks in both formats, the shared guarded base, reference solutions, verifiers, documentation, and the real-model trajectory dataset under `trajectories/`. Internal audit/validation dossiers and custom datasets/services are not included; commercial use requires a separate written license. No task was simplified for the public release.

---

## 任务覆盖 · Task Coverage

| Task ID | 任务 | 类别 · 应用 | 任务类型 | 难度¹ | 验证器 | Oracle / NOP |
|---|---|---|---|---|---:|---:|
| `task_01` | 供应商账本对账 | `libreoffice_calc` · LibreOffice Calc | 电子表格对账 | L3 | 87 项检查 | 1.0 / 0.0 |
| `task_02` | 事故复盘定稿 | `libreoffice_writer` · LibreOffice Writer + Mousepad | 政策驱动的文档撰写 | L3 | 70 项检查 | 1.0 / 0.0 |
| `task_03` | HarborOps 异常订单处理 | `chrome` · Chromium + 本地 ERP 应用 | 浏览器 ERP 异常处理 | L4 | 48 项检查 | 1.0 / 0.0 |
| `task_04` | 工作坊日程安排 | `chrome` · Chromium + 本地 ScheduleHub 应用 | 日历约束排程 | L4 | 26 项检查 | 1.0 / 0.0 |
| `task_05` | 收件箱分拣与归档 | `os` · Thunar / Mousepad / Xpdf / Ristretto / File Roller | 桌面文件分拣与归档 | L3 | 21 项检查 | 1.0 / 0.0 |

> ¹ 难度为**基于规则的复杂度标签**，并非多模型校准结果；本版本**未**运行多模型难度校准，详见 [难度校准披露](#难度校准披露--difficulty-calibration-disclosure)。

**任务要点**

- **`task_01` — 供应商账本对账**：在 LibreOffice Calc 中处理 12 行、四种货币的供应商账本：按 FX Rates 表换算并保留两位小数，标记相同 Vendor + Invoice # 的重复记录，创建按部门字母顺序排列、含 `TOTAL` 行与柱状图的 `Reconciliation` 工作表；保存审阅副本并导出完整工作簿 PDF，保持原始文件不变。
- **`task_02` — 事故复盘定稿**：在 LibreOffice Writer 中根据原始记录与政策摘录完成 INC-2291 复盘：按政策判定严重级别，补全五个 UTC 时间线里程碑、根因说明，并填写三项已同意行动项的类型、内容、负责人与截止日期，同时排除未同意建议。
- **`task_03` — HarborOps 异常订单处理**：在本地 HarborOps Web 应用中结合客户备注、库存记录与计费政策处理三个异常订单：修正地址、替换缺货商品、取消重复扣费订单并填写原因、严格保持无关记录不变，并发送列出各订单最终状态与金额的交接邮件。
- **`task_04` — 工作坊日程安排**：在本地 ScheduleHub 日历应用中结合工作时间、已有日程、会议室设备与运营消息中的视频链接，安排 90 分钟的 Q1 Launch Readiness Workshop；先取消临时占用，再创建唯一有效活动并发送邀请。
- **`task_05` — 收件箱分拣与归档**：仅使用桌面 GUI 应用，按照桌面政策对收件箱中 8 个混合条目分类、重命名、归档，分离逐字节相同的重复文件，创建报告压缩包并生成排序 CSV 清单；所有应用运行在严格 GUI-only 进程守卫之下。

---

## 数据集统计 · Dataset Statistics

| 指标 · Metric | 公开版本（本仓库）· Public Release |
|---|---:|
| 任务数 · Tasks | 5（`task_01`–`task_05`） |
| 应用类别 · Categories | 4（`libreoffice_calc`、`libreoffice_writer`、`chrome` ×2、`os`） |
| 固定验证检查数 · Fixed checks | 252（214 目标 / 38 不变量） |
| 预计 GUI 动作数 · Estimated actions | 380 |
| 难度标签（规则标注）· Labels | L3 ×3、L4 ×2 |
| 数据格式 · Formats | Harbor 原生 + OSWorld 兼容 |
| 轨迹数量 · Trajectories | 16 条历史轨迹（v3.1.0：3 成功 / 13 模型失败，2,232 张截图）+ 5 条录屏运行轨迹（v3.2.0：546 步，539 张截图） |
| 录屏运行 · Recorded runs | 5 个任务：4 成功 / 1 完成；共 2895.0 秒视频，129.2 MB MP4 |
| 已验证运行架构 · Architecture | `linux/arm64` |
| Docker 镜像 · Images | 1 基础 + 5 任务镜像 |
| 任务包版本 · Task package version | `3.0.0`（`v3.1.0` 公开打包） |
| 许可 · License | Public Demo Dataset License（学术研究与评估免费；商业需书面授权） |

逐任务元数据、摘要哈希与 Oracle/NOP 结果见 [`INDEX.jsonl`](INDEX.jsonl)；机器可读清单见 [`bundle.json`](bundle.json)。

---


<a id="recordings"></a>
## 录屏与同步轨迹 · Recorded Runs & Full Interaction Videos

**v3.2.0** 在 [`recordings/`](recordings/README.md) 下为五个任务各补充一条完整真实 GUI 执行录屏。每个任务均提供：

- **任务定义（Task Definition）** — [`harbor/tasks/`](harbor/tasks/) 下的 Harbor 任务包与 [`osworld/`](osworld/) 下的 OSWorld JSON；
- **操作轨迹（Agent Trajectory）** — 原始 Harbor `computer-1` ATIF-v1.8 JSON 及全部观测截图；
- **完整操作录屏（Full Interaction Recording）** — 从环境初始化到任务结束的真实桌面连续 `recording.mp4`；
- **执行结果（Execution Result）** — 官方验证器 `reward.json` / `checks.json`、最终回答、采集产物与运行摘要；
- **环境信息（Environment Information）** — 任务环境定义与录屏元数据（UTC 起止时间、采集参数）。

| Task | Description | Trajectory | Recording | Result |
|---|---|---|---|---|
| `task_01` | Vendor Ledger Reconciliation | [JSON](recordings/task_01/trajectory.json) | [MP4](recordings/task_01/recording.mp4) | Completed · reward 0.00 (86/87) |
| `task_02` | Incident Postmortem Finalization | [JSON](recordings/task_02/trajectory.json) | [MP4](recordings/task_02/recording.mp4) | Success · reward 1.00 (70/70) |
| `task_03` | HarborOps Order Exception Resolution | [JSON](recordings/task_03/trajectory.json) | [MP4](recordings/task_03/recording.mp4) | Success · reward 1.00 (48/48) |
| `task_04` | Workshop Scheduling | [JSON](recordings/task_04/trajectory.json) | [MP4](recordings/task_04/recording.mp4) | Success · reward 1.00 (26/26) |
| `task_05` | Inbox Triage and Archive | [JSON](recordings/task_05/trajectory.json) | [MP4](recordings/task_05/recording.mp4) | Success · reward 1.00 (21/21) |

| Task | 视频时长 | 分辨率 | 帧率 | 编码 / 像素格式 | 大小 |
|---|---:|---|---:|---|---:|
| `task_01` | 10:06 | 1280×800 | 15/1 | h264 / yuv420p | 20.5 MB |
| `task_02` | 16:33 | 1280×800 | 15/1 | h264 / yuv420p | 42.6 MB |
| `task_03` | 2:41 | 1280×800 | 15/1 | h264 / yuv420p | 20.3 MB |
| `task_04` | 4:57 | 1280×800 | 15/1 | h264 / yuv420p | 33.8 MB |
| `task_05` | 13:58 | 1280×800 | 15/1 | h264 / yuv420p | 11.9 MB |

- **采集方式**：Harbor 0.27.0 `computer-1` v1.0.0 + `anthropic/deepseek-v4.1-flash`（`anthropic_messages`）真实模型执行，桌面 1280×800，单并发逐任务运行；容器内 `ffmpeg -f x11grab` 对真实 Xvfb `:1` 桌面连续采集并绘制鼠标指针，从 agent 第一轮之前开始直至 Harbor 关闭任务容器。不是截图拼接、不是轨迹回放、无剪辑或宣传包装。
- **同一次执行**：每个 `recordings/task_0X/` 中的轨迹、录屏、对齐映射、验证器结果与产物来自**同一次 Harbor trial**。原始分片 MP4 保留在仓库外；发布 MP4 为无损流拷贝封装，或在需要压缩体积时按 `summary.json` → `video.published_encoding` 记录的单次转码生成。
- **仅录屏叠加层**：采集环境在完全相同的 v3.1.0 任务镜像上仅增加 `ffmpeg` 与录屏进程；任务指令、初始状态、进程守卫、验证器、期望值与产物均未修改。验证器仍在独立官方镜像中运行。
- **对齐与校验**：`alignment.json` 将每个 ATIF 步骤锚定到基于 UTC 挂钟的视频时间偏移，并为每个动作给出 `action_window_seconds`；`alignment_verification.json` 独立校验整帧观测截图与视频采样帧的一致性（均值/最小值见 [`recordings/README.md`](recordings/README.md)）。末尾 `done` 步骤可能略晚于最后一个已落盘分片；最终视频帧已与最后一个观测截图核对一致。
- **文件入口**：[`recordings/README.md`](recordings/README.md) · [`recordings/MANIFEST.json`](recordings/MANIFEST.json) · [`docs/RECORDING_FORMAT.md`](docs/RECORDING_FORMAT.md)。v3.1.0 历史轨迹数据集 [`trajectories/`](trajectories/README.md) 保持原样。

> **结果说明（`task_01`）**：`task_01` 为真实的已完成但未成功录屏运行（reward 0.00，**86/87 项检查**）。唯一未通过项为 `pdf_has_transactions_header`：模型导出的 PDF 事务表头在 J 列被截断（`Amount (UDuplicate?`，缺少 `Amount (USD)` / `Duplicate?` 完整表头）。5 次完整录制重试均复现该模型能力限制（最好 86/87，另见 84/87、59/87）；打包样本为其中一次最佳完整录制。录屏、轨迹、验证器结果与产物来自同一次 Harbor trial，不声称成功。
>
> **Result note (`task_01`):** a genuine completed non-success recorded run (reward 0.00, 86/87 checks); the only failed check is `pdf_has_transactions_header` (model-exported PDF Transactions header truncated at column J). Five recorded retries reproduced the limitation (best 86/87); the packaged run is a best complete recorded attempt and no success is claimed.

---

## 轨迹数据集 · Trajectory Dataset

本仓库在 [`trajectories/`](trajectories/README.md) 下保留 v3.1.0 历史真实模型 GUI 轨迹数据集，由 Harbor 的 `computer-1` agent 在五个任务包上运行生成；v3.2.0 新增的录屏运行及其同步成功轨迹位于 [`recordings/`](recordings/README.md)：

| Task ID | 成功轨迹 | 模型失败轨迹 | 合计 |
|---|---:|---:|---:|
| `task_01` | 0 | 6 | 6 |
| `task_02` | 0 | 3 | 3 |
| `task_03` | 1 | 0 | 1 |
| `task_04` | 1 | 0 | 1 |
| `task_05` | 1 | 4 | 5 |
| **合计** | **3** | **13** | **16** |

- **成功轨迹（Success）**：完成运行且官方评分 `reward=1.0`（全部固定验证器检查通过）的轨迹。
- **失败轨迹（Failure）**：完成运行、评分有效（`reward_valid=true`，无环境异常）且 `reward<1.0` 由模型输出/行为导致的轨迹；环境/工具故障、中止运行与验证器误判不计入。
- 目录按任务组织：`trajectories/task_0X/{success,failed/<attempt_label>}`；每次尝试包含 `trajectory.json`（ATIF JSON）、WebP 截图、`verifier/`、`artifacts/`、`final_answer.txt` 与 `summary.json`；记录的失败尝试还包含 `episodes/` 提示/响应日志。每个 OSWorld 任务 JSON 的 `trajectory` 字段指向对应 `trajectories/task_0X` 目录。
- 机器可读的数量、路径与逐文件哈希见 [`trajectories/MANIFEST.json`](trajectories/MANIFEST.json)；字段说明与解析示例见 [`docs/TRAJECTORY_FORMAT.md`](docs/TRAJECTORY_FORMAT.md) 与 [`trajectories/README.md`](trajectories/README.md)。

**轨迹统计**：当前收集共 3 条官方成功轨迹、13 条模型失败轨迹、16 条轨迹，覆盖 5 个任务；其中 task_03/task_04 没有符合条件的模型失败轨迹，task_01/task_02 暂无官方 `reward=1.0` 成功轨迹。

---

## 仓库结构 · Repository Layout

```text
TuChong-OSWorld/
├── README.md / README.zh-CN.md   # 英文 / 中文说明
├── LICENSE / NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # 引用元数据
├── DATA_CARD.md / DATA_CARD.zh-CN.md  # 数据卡（英文原版 / 中文译本）
├── INDEX.jsonl                   # 任务索引（5 条）
├── bundle.json                   # 机器可读数据包清单
├── CHECKSUMS.sha256              # SHA-256 校验和
├── CHANGELOG.md
├── assets/                       # 仓库资源
├── tools/verify_dataset.py       # 完整性校验（任务 + 轨迹）
├── docs/                         # 格式、轨迹、录屏、安全、验证器、环境、校准、局限文档
├── images/
│   ├── images.jsonl              # 镜像清单
│   └── README.md
├── trajectories/                 # v3.1.0 历史真实模型轨迹数据集
│   ├── README.md
│   ├── MANIFEST.json             # 数量、路径、逐文件哈希
│   └── task_01/ … task_05/       # 每任务 success/ 与 failed/ 目录
├── recordings/                   # v3.2.0 录屏运行：视频 + 同步轨迹
│   ├── README.md
│   ├── MANIFEST.json             # 数量、视频参数、逐文件哈希
│   └── task_01/ … task_05/       # recording.mp4、trajectory.json、alignment.json、summary.json、verifier/、artifacts/
├── harbor/                       # Harbor 原生包
│   ├── build.sh                  # 构建基础镜像与五个任务镜像
│   ├── dataset.toml              # 数据集清单（含任务树摘要）
│   ├── common/                   # 共享受保护桌面基础环境
│   └── tasks/
│       ├── task_01_vendor_reconciliation/
│       ├── task_02_incident_postmortem/
│       ├── task_03_order_exceptions/
│       ├── task_04_workshop_scheduling/
│       └── task_05_inbox_triage/
└── osworld/                      # OSWorld 兼容包
    ├── README.md
    ├── task_index.json / task_images.json
    ├── evaluation_examples/      # 任务 JSON 与 UUID 列表
    └── adapter/                  # Docker provider + strict/compat 桥接
```

预构建 Docker 镜像归档超出 Git 仓库体积限制，作为 GitHub Release 资产发布，详见 [快速上手](#快速上手--quick-start)。

---

## 快速上手 · Quick Start

**环境要求**

- 支持 **`linux/arm64`** 的 Docker Engine（已验证架构；原生 x86_64 未认证），约 6 GB 可用磁盘。
- 运行 Harbor 原生格式需 [Harbor](https://github.com/harbor-framework/harbor) `0.27.0`。
- 运行 `tools/verify_dataset.py` 需 Python ≥ 3.11。
- 下载/加载镜像归档需 `git`、`curl` 或 `gh`、`zstd`。
- 运行 OSWorld 兼容格式需未修改的 OSWorld 仓库（commit `824274da89357f35f0be3d2dcb5c1f568c0ebf80`）及其 Python 依赖。
- 验证器镜像（`python:3.12-slim` + 固定版本 `openpyxl`/`pypdf`/`python-docx`）首次运行时构建，需要访问 PyPI（或本地已有镜像缓存）。

**Release 资产**（`v3.1.0`）

| 资产 | 大小 | SHA-256 |
|---|---|---|
| `TuChong-OSWorld-v3.1.0-images-arm64.tar.zst` — 预构建 arm64 镜像（基础 + 5 个任务） | 815,041,051 字节（约 777 MiB） | `442ce7e8fd33c02b4b1eb23a396255d7464dec41728ba2d468e526434da95a20` |
| `TuChong-OSWorld-v3.1.0.tar.zst` — 仓库 + 镜像一站式完整包 | 见 Release 说明 | 见 Release 说明 |

```bash
# 1) 克隆仓库
git clone https://github.com/tuchong-ai/TuChong-OSWorld.git
cd TuChong-OSWorld

# 2) 下载预构建 arm64 镜像包到 images/
gh release download v3.1.0 \
  -R tuchong-ai/TuChong-OSWorld \
  -O images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst \
  TuChong-OSWorld-v3.1.0-images-arm64.tar.zst
# 或
curl -L -o images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-OSWorld/releases/download/v3.1.0/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst

# 3) 校验完整性
shasum -a 256 -c CHECKSUMS.sha256
python3 tools/verify_dataset.py .

# 4) 加载六个 Docker 镜像
zstd -d images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar && rm /tmp/tuchong-osworld-images.tar

# 备选：从源码构建（需访问 snapshot.debian.org）
# (cd harbor && bash build.sh)

# 5) Harbor 原生参考运行
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
# 预期：oracle reward 1.0（87/87 检查），nop reward 0.0（3/87）
# 对 task_02_incident_postmortem、task_03_order_exceptions、task_04_workshop_scheduling、task_05_inbox_triage 重复上述命令

# 6) 通过官方 OSWorld harness 运行 OSWorld 兼容格式
git clone https://github.com/xlang-ai/OSWorld.git /path/to/OSWorld
(cd /path/to/OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80)
# 在当前 Python 环境安装 OSWorld 依赖（见 docs/OSWORLD_FORMAT.md）
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
# 预期：result.json status 为 "ok"，reward 1.0

# 7) 查看轨迹数据集
python3 tools/verify_dataset.py .
ls trajectories/
```

**一站式完整包** `TuChong-OSWorld-v3.1.0.tar.zst`（Release 资产）包含本仓库 `v3.1.0` 全部内容及镜像归档，解压后开箱即可通过 `CHECKSUMS.sha256` 校验全部 7,202 个被校验文件。（`README*`、`LICENSE`、`CITATION.cff`、`.gitignore`、`assets/` 与 `CHECKSUMS.sha256` 自身按设计不纳入校验覆盖范围，详见 `tools/verify_dataset.py`。）

---

## 任务格式 · Task Format

每个任务位于 `harbor/tasks/<dir>/`：

| 路径 | 作用 |
|---|---|
| `instruction.md` | 暴露给 Agent 的精确提示（与 OSWorld JSON `instruction` 一致）。 |
| `task.toml` | Harbor 配置：任务名/版本、类别、难度标签、产物路径、超时、镜像、资源、`network_mode = "no-network"`。 |
| `task_spec.md` | 目标、必需结果、期望值与验证器概述。 |
| `environment/Dockerfile` | 基于 `osworld-v3-base:1.0.0` 与固定 Debian 快照构建的任务镜像。 |
| `environment/init_state.py` | root 执行的确定性初始状态生成脚本。 |
| `environment/entrypoint.sh` | 启动受保护的桌面会话与任务应用。 |
| `solution/solve.sh` | 程序化 Oracle 参考解（可信；真实 GUI 轨迹见 `trajectories/`）。 |
| `tests/verify.py` | 固定检查清单验证器；全部检查通过才 `reward = 1.0`。 |
| `tests/expected.json` | 验证器使用的期望事实/值。 |
| `tests/golden/` | 逐字节 golden 夹具（`task_05`）。 |
| `tests/test.sh`、`tests/Dockerfile` | Harbor 独立验证器运行脚本与固定依赖镜像。 |

完整说明与摘要哈希见 [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) 与 [`INDEX.jsonl`](INDEX.jsonl)。

---

## Harbor 格式 · Harbor Format

`harbor/` 为 Harbor 原生数据集：

```bash
cd harbor && bash build.sh        # 构建基础镜像与五个任务镜像（或 docker load 预构建归档）
cd ..
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
```

- 任务 schema `1.4`，已在 Harbor `0.27.0` 上验证。
- `[verifier] environment_mode = "separate"`：验证器在独立容器中针对收集到的产物运行。
- `[environment].docker_image` 指向预构建任务镜像标签；需先执行 `harbor/build.sh` 或 `docker load` Release 镜像归档。
- `harbor/dataset.toml` 列出全部五个任务及其任务树摘要。

详见 [`harbor/README.md`](harbor/README.md) 与 [`docs/HARBOR_FORMAT.md`](docs/HARBOR_FORMAT.md)。

---

## OSWorld 兼容格式 · OSWorld-Compatible Format

`osworld/` 提供标准 OSWorld 任务 JSON、扁平 UUID 列表、Docker provider、产物 getter、验证器 metric，以及接入**未修改官方 OSWorld harness**（commit `824274da...`）的适配器：

```bash
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
```

关键边界：

- **strict 模式（默认）**：模型动作仅限受保护的 Python `pyautogui` 命令（`/execute` 的 `["python","-c",code]` 与 `/run_python`）；bash/shell/非 Python 请求返回 HTTP 403。
- **compat 模式（`OSWORLD_ADAPTER_ALLOW_BASH=1`）**：官方 bash 类 Agent 需要此模式；明确**不是 GUI-only**，不得与 strict GUI-only 结果混合报告。
- **Docker provider，非 VM 快照**：任务 JSON 的 `snapshot` 字段为遗留元数据；reset 启动全新容器。
- **运行入口**：使用 `osworld/adapter/run_task.py` 或 `from adapter.install import install`；原生上游 `run.py` 不能直接加载扁平布局。
- **与 Harbor 评分一致**：同一份 `tests/verify.py` 由 `osw_task_verifier` 指标调用，奖励与检查计数完全相同。
- **轨迹关联**：任务 JSON 的 `trajectory` 字段指向匹配的 `trajectories/task_0X` 目录，详见 [`docs/TRAJECTORY_FORMAT.md`](docs/TRAJECTORY_FORMAT.md)。

详见 [`osworld/README.md`](osworld/README.md) 与 [`docs/OSWORLD_FORMAT.md`](docs/OSWORLD_FORMAT.md)。

---

## 质量与评测 · Quality & Evaluation

| 门禁 | 结果 |
|---|---|
| 固定检查清单验证器 | 5 个任务共 252 项检查（87 / 70 / 48 / 26 / 21）；全部通过才 1.0；产物缺失/损坏 fail-closed |
| Harbor Oracle / NOP | 5/5 Oracle = 1.0，5/5 NOP = 0.0 |
| 官方 OSWorld `DesktopEnv` Oracle / NOP | 5/5 Oracle = 1.0，5/5 NOP = 0.0；奖励与检查计数与 Harbor 完全一致 |
| 双格式一致性 | 任务数、UUID、指令、镜像、验证器、产物路径与评分一致 |
| 验证器变异矩阵 | 五个任务 104/104 独立用例 PASS（18/25/29/16/16：Oracle、NOP、正/负向变异、矛盾、否定、重复、缺失、多余、跨文件不一致、对抗性损坏输入、回归） |
| 进程守卫安全 | 守卫矩阵 14/14 PASS |
| GUI / PyAutoGUI 行为 | 12/12 PASS |
| 轨迹数据集完整性 | 3 条成功 + 13 条模型失败轨迹；数量/路径/检查结果一致，ATIF 全部可解析，2,216 条观测截图引用全部可解析（共 2,232 张 WebP 截图，含 16 张初始截图）；由 `tools/verify_dataset.py` 强制校验 |
| 数据集完整性 | `tools/verify_dataset.py` ALL PASS；`CHECKSUMS.sha256` 覆盖全部 7,202 个被校验载荷文件与镜像归档（元数据文档按设计排除） |
| 安全 / 许可扫描 | 无凭据、主机路径或内部 URL；第三方运行时与 Agent 声明见 `THIRD_PARTY_NOTICES.md` |

**验证器设计**：每项检查均有名称且相互独立；期望值保存在 `tests/expected.json` 与 golden 夹具中；验证器结构化解析工作簿/PDF/DOCX/状态/压缩包内容，必要时应用语义规则（如 `task_03` 的肯定式重复扣费原因与邮件否定/矛盾检测），并拒绝重复、多余行/列/记录、缺失项、跨文件不一致及旁路状态被修改。

**进程守卫**：任务应用以 `oai` 身份在 `harbor/common/desktop_guard.py` 下运行：Landlock 文件/执行/TCP 规则、seccomp `SECCOMP_RET_TRACE` 执行中介 + ptrace 监督 + tracee 视角 `openat2` inode 解析、按应用允许列表、隔离 Python 启动（`-I -S -B`）。`task_05` 采用严格 GUI-only 边界，含原生压缩插件 helper 与对端认证 dispatcher。详见 [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md)。

完整验证器规格见 [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md)；方法论与披露见 [`DATA_CARD.zh-CN.md`](DATA_CARD.zh-CN.md)。

---

## 可复现性 · Reproducibility

- **钉定基础镜像**：`debian:bookworm-slim@sha256:e67eeead...`（任务镜像）与 `python:3.12-slim@sha256:5b5fe8...`（验证器镜像）；固定 Debian 快照 `20261215T000000Z`；验证器包版本钉定（`openpyxl==3.1.5`、`pypdf==5.1.0`、`python-docx==1.1.2`）。
- **确定性初始状态**：root 执行的 `init_state.py` 以固定 zip 时间戳与元数据生成素材。
- **钉定镜像**：预构建 arm64 镜像作为 Release 资产发布，SHA-256 记录于 `CHECKSUMS.sha256`；`images/images.jsonl` 记录镜像 ID 与大小。
- **摘要哈希**：`INDEX.jsonl` 记录指令、环境树、验证器与期望值 SHA-256；`harbor/dataset.toml` 记录任务树摘要；`trajectories/MANIFEST.json` 记录轨迹文件哈希。
- **自检**：`python3 tools/verify_dataset.py .` 校验 bundle、索引、任务/OSWorld 一致性、摘要、轨迹数据集与校验和。
- **参考运行**：五个任务在 Harbor 与官方 OSWorld `DesktopEnv` 上均为 Oracle 1.0 / NOP 0.0，检查计数一致。
- **架构**：运行时验证在原生 `linux/arm64` 完成；原生 `x86_64` 受保护运行时**未认证**，详见 [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md)。
- **轨迹来源**：真实模型轨迹使用 Harbor `0.27.0`、`computer-1` v1.0.0、模型 `anthropic/deepseek-v4.1-flash`（`anthropic_messages`）、1280×800 截图、temperature 0.7、未显式设置 `reasoning_effort`/thinking budget；详见 [`trajectories/README.md`](trajectories/README.md)。

---

## 数据获取 · Data Access

本仓库公开版本数据（全部五个任务包与轨迹数据集）按仓库 [`LICENSE`](LICENSE) 免费供**非商业学术研究与评估**使用；商业用途、企业内部评测、再分发与定制数据服务需另行取得图虫 AI 实验室的书面授权。

The public release data in this repository — all five task packages and the trajectory dataset — is free for non-commercial academic research and evaluation under the repository LICENSE. Commercial use, internal business evaluation, redistribution, and custom dataset services require a separate written license.

| 数据层级 | 学术研究 | 商业用途 |
|---|---|---|
| **公开版本（Public Release）** | 按仓库许可免费下载 | 联系获取商业授权 |
| **定制数据与服务（Custom Dataset / Services）** | 单独沟通 | 定制商业报价 |

**商业与定制服务**：公开任务包与轨迹数据集的商业授权；定制任务开发、更多应用场景、私有评测环境与客户 Agent harness 适配。公开版本包含全部五个任务与轨迹；内部审计/验证档案与定制数据不在本仓库内。

**申请方式**：发送邮件，注明姓名、所属机构、职位、用途（学术 / 商业）与目标数据集；团队审核后回复授权条款与报价。详见 [联系方式](#联系方式--contact)。

---

## 难度校准披露 · Difficulty Calibration Disclosure

**多模型难度校准：未运行 / 未验证。**

本仓库的 L3/L4 标签为**基于规则的复杂度标签**，依据指令、步骤数、约束与验证器结构推导；本次发布未运行多模型评测。轨迹集合是单模型探索性轨迹，不是多模型难度校准结果。不应将其用于排行榜或多模型排名结论。校准设计（模型分层、strict/compat 分离、重复次数、指标、天花板效应检查）见 [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)。

---

## 许可与引用 · License & Citation

- 公开版本数据仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- Public release data is licensed for **non-commercial academic research and evaluation** — free to use, **no redistribution or re-release**, **citation required**; commercial use requires a written license. See [`LICENSE`](LICENSE).
- 任务内容、验证器、适配器、进程守卫与文档为图虫 AI 实验室专有；第三方运行时软件（Debian 软件包、LibreOffice、Chromium、XFCE、Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip、Python 库）保留其各自许可，详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- 上游 OSWorld harness 为外部 Apache-2.0 软件，未内置于本仓库。

如本数据集对你的研究有帮助，请引用：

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

## 联系方式 · Contact

| 渠道 | 联系方式 |
|---|---|
| 📧 **邮箱** | <a href="mailto:&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;">&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;</a> |
| 🌐 **AIGC 数据平台** | [stock.tuchong.com/landing-page/aigc](https://stock.tuchong.com/landing-page/aigc?source=tc_pc_home) |
| 🏢 **组织** | [github.com/tuchong-ai](https://github.com/tuchong-ai) |

如果需要更大规模的任务数据、更多应用场景、定制化 Benchmark 环境或商业授权，可联系图虫 AI 实验室。

---

<div align="center">

**TuChong-OSWorld v3.1.0** — 面向 GUI / Computer-Use 智能体的真实桌面任务：环境受保护、结果可验证、真实轨迹可复用

**Realistic desktop workflows for GUI and computer-use agents, with guarded environments and verifiable outcomes**

</div>
