<div align="center">

# TuChong-OSWorld

**An OSWorld-compatible GUI and computer-use benchmark with executable desktop tasks, guarded environments, and verifiable outcomes**

**面向真实桌面环境的 GUI / Computer-Use 智能体评测基准：任务可执行、环境受保护、结果可验证**

[![Demo Tasks](https://img.shields.io/badge/Demo_Bundle-3_Tasks-3B82F6?style=flat-square)](#task-coverage--任务覆盖)
[![Categories](https://img.shields.io/badge/Applications-Calc_%C2%B7_Browser_%C2%B7_OS-10B981?style=flat-square)](#task-coverage--任务覆盖)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-156_Fixed-8B5CF6?style=flat-square)](#quality--evaluation--质量与评测)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#reproducibility--可复现性)
[![Release](https://img.shields.io/badge/Release-v3.0.0-6B7280?style=flat-square)](https://github.com/tuchong-ai/TuChong-OSWorld/releases/tag/v3.0.0)
[![Access](https://img.shields.io/badge/Access-Demo_Free_%C2%B7_Full_by_License-EF4444?style=flat-square)](#data-access--数据获取)

<p>
  <a href="#dataset-overview--数据集概览">Overview</a> ·
  <a href="#public-demo--公开样例">Public Demo</a> ·
  <a href="#task-coverage--任务覆盖">Tasks</a> ·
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

This repository hosts the **public demo release** (`v3.0.0`) of Tuchong-OSWorld 3.0: **3 tasks** selected from the acceptance-verified 3.0 release, spanning 3 application categories, with **156 fixed verifier checks** in total. The public demo is free for non-commercial academic research and evaluation. The full Tuchong-OSWorld 3.0 benchmark (**5 tasks, 4 categories, 252 checks**), additional applications and scenarios, and custom dataset services are available under commercial licensing — see [Data Access](#data-access--数据获取).

本仓库发布 **Tuchong-OSWorld 3.0 的公开 Demo（`v3.0.0`）**：从已验收的 3.0 最终版本中精选 **3 个任务**，覆盖 3 个应用类别，共 **156 项固定验证检查**。公开 Demo 免费供非商业学术研究与评估使用；完整 Tuchong-OSWorld 3.0 基准（**5 个任务、4 个类别、252 项检查**）、更多应用场景与定制数据服务通过商业授权提供，详见 [Data Access · 数据获取](#data-access--数据获取)。

> **Release line.** Tuchong-OSWorld 3.0 is the public release version. Task content, verifiers, and scoring logic are the accepted 3.0 artifacts; only repository layout and packaging metadata were adapted for this public demo (see [`CHANGELOG.md`](CHANGELOG.md)).

---

## Public Demo · 公开样例

This repository is **not** the complete dataset. It contains a curated, independently runnable subset:

- **What is public:** three complete tasks in both Harbor-native and OSWorld-compatible formats, their shared guarded desktop base, initialization scripts, Oracle reference solutions, verifiers, expected-value files, and documentation.
- **What is not public:** the remaining tasks of the 5-task Tuchong-OSWorld 3.0 benchmark, extended evaluation/audit materials, and any custom datasets. The full benchmark task list and private task content are not disclosed in this repository.
- **Nothing was simplified for the demo:** instructions, environments, verifiers, expected values, golden fixtures, and scoring logic are unchanged from the accepted 3.0 release.

本仓库**不是**完整数据集，而是从 3.0 完整数据中独立筛选的公开子集：公开 3 个完整任务及共享受保护桌面基础环境；其余任务、完整基准与定制数据不随仓库公开。公开任务未做任何简化或降质。

---

## Task Coverage · 任务覆盖

| Task ID | Task · 任务 | Category · 应用 | Task Type · 类型 | Difficulty¹ | Verifier | Oracle / NOP |
|---|---|---|---|---|---:|---:|
| `task_01` | Vendor Ledger Reconciliation · 供应商账本对账 | `libreoffice_calc` · LibreOffice Calc | spreadsheet reconciliation · 电子表格对账 | L3 | 87 checks | 1.0 / 0.0 |
| `task_03` | HarborOps Order Exception Resolution · 异常订单处理 | `chrome` · Chromium + local ERP app | browser ERP exception handling · 浏览器 ERP 异常处理 | L4 | 48 checks | 1.0 / 0.0 |
| `task_05` | Inbox Triage and Archive · 收件箱分拣与归档 | `os` · Thunar / Mousepad / Xpdf / Ristretto / File Roller | desktop file triage + archive · 桌面分拣归档 | L3 | 21 checks | 1.0 / 0.0 |

> ¹ Difficulty is a **rubric-based complexity label**, not a multi-model calibrated measurement. Multi-model difficulty calibration has **not** been run; see [Difficulty Calibration](#difficulty-calibration-disclosure--难度校准披露).
>
> ¹ 难度为**基于规则的复杂度标签**，并非多模型校准结果；本版本**未**运行多模型难度校准。

**Task highlights · 任务要点**

- **`task_01` — Vendor Ledger Reconciliation.** Reconcile a 12-row, four-currency ledger in LibreOffice Calc: convert amounts using the FX Rates sheet rounded to two decimals, flag duplicate Vendor + Invoice # combinations, build an alphabetically ordered `Reconciliation` sheet with `TOTAL` and a column chart, save the reviewed workbook and export the entire workbook to PDF while leaving the original unchanged.
- **`task_03` — HarborOps Order Exception Resolution.** Resolve three blocked orders in the local HarborOps web application using customer notes, inventory records, and billing policy: fix an address, replace an out-of-stock item, cancel a duplicate-charged order with a credit reason, preserve all unrelated records exactly, and send one handoff email listing each order's final status and total.
- **`task_05` — Inbox Triage and Archive.** Follow a Desktop policy using only GUI applications to classify, rename, and file eight mixed items from the inbox, isolate a byte-identical duplicate, create a zip archive of the reports, and write a sorted CSV manifest — with all applications running under a strict GUI-only process guard.

---

## Dataset Statistics · 数据集统计

| Metric | Public Demo (this repo) | Full Tuchong-OSWorld 3.0 (licensed) |
|---|---:|---:|
| Tasks | 3 | 5 |
| Application categories | 3 (`libreoffice_calc`, `chrome`, `os`) | 4 |
| Fixed verifier checks | 156 (129 goal / 27 invariant) | 252 |
| Estimated GUI actions | 240 | 380 |
| Difficulty labels (rubric) | L3 ×2, L4 ×1 | L3 ×3, L4 ×2 |
| Formats | Harbor-native + OSWorld-compatible | Harbor-native + OSWorld-compatible |
| Verified runtime architecture | `linux/arm64` | `linux/arm64` |
| Docker images | 1 base + 3 task images | 1 base + 5 task images |
| License | Demo License (academic, free) | Written commercial license |

Per-task metadata, digests, and Oracle/NOP results are in [`INDEX.jsonl`](INDEX.jsonl); the machine-readable bundle manifest is [`bundle.json`](bundle.json).

---

## Repository Layout · 仓库结构

```
TuChong-OSWorld/
├── README.md                     # This file · 本文件
├── README.zh-CN.md               # Chinese README · 中文说明
├── LICENSE                       # Demo dataset license · 样例数据许可
├── NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # Citation metadata · 引用元数据
├── DATA_CARD.md                  # Data card (canonical, EN) · 数据卡（英文原版）
├── DATA_CARD.zh-CN.md            # Data card (Chinese) · 数据卡中文译本
├── INDEX.jsonl                   # Task index (3 entries) · 任务索引
├── bundle.json                   # Machine-readable bundle manifest · 数据包清单
├── CHECKSUMS.sha256              # SHA-256 checksums · 校验和
├── CHANGELOG.md
├── assets/                       # Repository assets · 仓库资源
├── tools/
│   └── verify_dataset.py         # Integrity verification · 完整性校验
├── docs/
│   ├── TASK_FORMAT.md            # Task package format · 任务格式
│   ├── HARBOR_FORMAT.md          # Harbor-native format · Harbor 格式
│   ├── OSWORLD_FORMAT.md         # OSWorld-compatible format · OSWorld 兼容格式
│   ├── SECURITY_MODEL.md         # Guard and trust boundary · 安全模型
│   ├── VERIFIER_SPEC.md          # Fixed-check verifier spec · 验证器规格
│   ├── ENVIRONMENT_BUILD.md      # Images, build contract, architecture · 环境构建
│   ├── DIFFICULTY_CALIBRATION.md # Calibration status and design · 难度校准
│   └── KNOWN_LIMITATIONS.md      # Disclosures · 已知局限
├── images/
│   ├── images.jsonl              # Image manifest · 镜像清单
│   └── README.md
├── harbor/                       # Harbor-native package · Harbor 原生包
│   ├── build.sh                  # Build base + task images · 构建脚本
│   ├── dataset.toml              # Dataset manifest with tree digests
│   ├── common/                   # Shared guarded desktop base · 共享基础环境
│   └── tasks/
│       ├── task_01_vendor_reconciliation/
│       ├── task_03_order_exceptions/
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
- The verifier image (`python:3.12-slim` + pinned `openpyxl`/`pypdf`) is built on first verifier use and needs PyPI access (or a prebuilt/cached image).

**Release assets · Release 资产** (`v3.0.0`)

| Asset | Size | SHA-256 |
|---|---|---|
| `TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst` — prebuilt arm64 images (base + 3 tasks) | 422,385,845 bytes (~403 MiB) | `d0a61891e73a39938647ce1e487c920b0142094285faf5a3d463c3c56f37ae5b` |
| `TuChong-OSWorld-v3.0.0-demo.tar.zst` — one-shot repository + images | see Release notes | published in the Release notes |

```bash
# 1) Clone this repository · 克隆仓库
git clone https://github.com/tuchong-ai/TuChong-OSWorld.git
cd TuChong-OSWorld

# 2) Download the prebuilt arm64 image archive into images/ · 下载预构建镜像包
gh release download v3.0.0 \
  -R tuchong-ai/TuChong-OSWorld \
  -O images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst \
  TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst
# or · 或
curl -L -o images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-OSWorld/releases/download/v3.0.0/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst

# 3) Verify integrity · 校验完整性
shasum -a 256 -c CHECKSUMS.sha256        # all files OK · 全部文件 OK
python3 tools/verify_dataset.py .         # structural verification · 结构校验

# 4) Load the four Docker images · 加载四个 Docker 镜像
zstd -d images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar && rm /tmp/tuchong-osworld-images.tar

# Alternative: build from source instead of loading the archive
# 备选：从源码构建（需访问 snapshot.debian.org）
# (cd harbor && bash build.sh)

# 5) Harbor-native reference runs · Harbor 参考运行
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
# Expected: oracle reward 1.0 (87/87 checks), nop reward 0.0 (3/87)
# Repeat with harbor/tasks/task_03_order_exceptions and harbor/tasks/task_05_inbox_triage

# 6) OSWorld-compatible run through the official harness · 通过官方 OSWorld harness 运行
git clone https://github.com/xlang-ai/OSWorld.git /path/to/OSWorld
(cd /path/to/OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80)
# Install OSWorld's Python dependencies into your environment (see docs/OSWORLD_FORMAT.md)
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
# Expected: result.json status "ok", reward 1.0
```

**One-shot archive · 一站式完整包**: `TuChong-OSWorld-v3.0.0-demo.tar.zst` (Release asset) contains this repository at tag `v3.0.0` **plus** the image archive, so after extraction `shasum -a 256 -c CHECKSUMS.sha256` verifies every file without further downloads.

**一站式压缩包** `TuChong-OSWorld-v3.0.0-demo.tar.zst`（Release 资产）包含本仓库 `v3.0.0` 全部内容及镜像归档，解压后开箱即可通过 `CHECKSUMS.sha256` 校验全部文件。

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
| `solution/solve.sh` | Programmatic Oracle reference solution (trusted, not a GUI trajectory). |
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
cd harbor && bash build.sh        # build base + three task images (or docker load the Release archive)
cd ..
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
```

- Task schema `1.4`; tested with Harbor `0.27.0`.
- `[verifier] environment_mode = "separate"` — the verifier runs in a fresh container built from `tests/Dockerfile` against collected artifacts.
- `[environment].docker_image` points at the prebuilt task image tags; Harbor uses locally present images. Build them with `harbor/build.sh` or load the Release archive first.
- `harbor/dataset.toml` lists the demo tasks and task-tree digests.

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
- **Runner:** use `osworld/adapter/run_task.py` or `from adapter.install import install`; stock upstream `run.py` does not consume the flat demo layout directly.
- **Scores match Harbor:** the same `tests/verify.py` runs via the `osw_task_verifier` metric, with identical reward and check counts.

See [`osworld/README.md`](osworld/README.md) and [`docs/OSWORLD_FORMAT.md`](docs/OSWORLD_FORMAT.md).

---

## Quality & Evaluation · 质量与评测

| Gate · 门禁 | Result · 结果 |
|---|---|
| Fixed-checklist verifiers | 156 checks across 3 tasks (87 / 48 / 21); reward 1.0 iff all pass; fail-closed on missing/corrupt artifacts |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0 (all checks), 3/3 NOP = 0.0 |
| Official OSWorld `DesktopEnv` Oracle / NOP | 3/3 Oracle = 1.0, 3/3 NOP = 0.0; identical rewards/check counts to Harbor |
| Dual-format consistency | Task count, UUIDs, instructions, images, verifiers, artifacts, and scores match across formats |
| Verifier mutation matrix | 63/63 independent cases PASS for the demo tasks (Oracle, NOP, positive/negative mutation, contradiction, negation, duplicate, missing, extra, adversarial corrupt input, regression) |
| Process guard security | Guard matrix 14/14 PASS — startup-hook isolation, loader/procfs aliases, TOCTOU, syscall denials, dispatcher peer auth, D-Bus activation block |
| GUI / PyAutoGUI behavior | 12/12 PASS — real X11 state changes through the strict adapter and shim |
| Dataset integrity | `tools/verify_dataset.py` ALL PASS; `CHECKSUMS.sha256` covers every payload file and the image archive |
| Security / license scan | No credentials, host paths, internal URLs, or bundled third-party creative assets |

**Verifier design.** Every check is named and independent; expected values are stored in `tests/expected.json` and golden fixtures. The verifier never trusts task input blindly: it parses workbook/PDF/DOCX/state/archive contents structurally, applies semantic rules where required (for example affirmative duplicate-charge reason and email negation/contradiction handling in `task_03`), and rejects duplicates, extra rows/columns/records, missing items, cross-file inconsistencies, and modified collateral state.

**Process guard.** Task applications run as `oai` under `harbor/common/desktop_guard.py`: Landlock filesystem/execute/TCP rules, seccomp `SECCOMP_RET_TRACE` exec mediation with a ptrace supervisor and tracee-view `openat2` inode resolution, per-app profiles, and isolated Python startup (`-I -S -B`). `task_05` runs with a strict GUI-only boundary including a native archive-plugin helper and peer-authenticated dispatcher. See [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md).

Full verifier specification: [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md). Full methodology and disclosures: [`DATA_CARD.md`](DATA_CARD.md).

---

## Reproducibility · 可复现性

- **Pinned bases:** `debian:bookworm-slim@sha256:e67eeead...` (task images) and `python:3.12-slim@sha256:5b5fe8...` (verifier images); fixed Debian snapshot `20261215T000000Z`; pinned verifier packages (`openpyxl==3.1.5`, `pypdf==5.1.0`).
- **Deterministic initial state:** root-run `init_state.py` scripts generate fixtures with fixed zip timestamps and metadata.
- **Pinned images:** prebuilt arm64 images are distributed as a Release asset with SHA-256 recorded in `CHECKSUMS.sha256`; `images/images.jsonl` records image IDs and sizes.
- **Digests:** `INDEX.jsonl` records instruction, environment-tree, verifier, and expected-value SHA-256 hashes; `harbor/dataset.toml` records task-tree digests.
- **Self-check:** `python3 tools/verify_dataset.py .` verifies the bundle, index, task/OSWorld consistency, digests, and checksums.
- **Reference runs:** Oracle 1.0 / NOP 0.0 on both Harbor and official OSWorld `DesktopEnv` for all three tasks, with identical check counts.
- **Architecture:** runtime verification was performed on native `linux/arm64`. Native `x86_64` guarded runtime is **NOT CERTIFIED** — see [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md).

---

## Data Access · 数据获取

This repository's demo bundle is **free for non-commercial academic research and evaluation**. The full Tuchong-OSWorld 3.0 benchmark is available under a paid written license for academic and commercial use.

本仓库的公开 Demo 免费供**非商业学术研究与评估**使用；完整 Tuchong-OSWorld 3.0 基准的学术与商业用途均需付费书面授权。

| Tier · 数据层级 | Academic Research · 学术研究 | Commercial Use · 商业用途 |
|---|---|---|
| **Public Demo** · 公开样例 | Free download under the Demo License · 免费下载 | Contact us for a commercial license · 联系获取商业授权 |
| **Full Benchmark** · 完整基准 | Paid license · 付费授权 | Paid license · 付费授权 |
| **Custom Dataset** · 定制数据 | Separate quote · 单独沟通 | Separate commercial quote · 定制商业报价 |

**What the full benchmark provides · 完整基准内容**

- All 5 tasks of Tuchong-OSWorld 3.0 across 4 application categories (252 fixed verifier checks), including the 3 public demo tasks and additional tasks not released here.
- Harbor-native and OSWorld-compatible packages, pinned task images, Oracle/NOP reference artifacts, and release audit documentation.
- Custom task authoring, additional applications/scenarios, private evaluation environments, and adaptation to customer agent harnesses.

**完整基准**提供 Tuchong-OSWorld 3.0 全部 5 个任务（4 个应用类别、252 项固定检查，含本仓库未公开的额外任务）、Harbor 与 OSWorld 双格式交付、钉定镜像、Oracle/NOP 参考产物及发布审计文档；同时支持定制任务开发、更多应用场景与私有评测环境适配。

**To apply · 申请方式**： email your name, institution, role, intended use (academic / commercial), and target dataset. The team will reply with license terms and pricing. See [Contact](#contact--联系方式).

---

## Difficulty Calibration Disclosure · 难度校准披露

**Multi-model difficulty calibration: NOT RUN / NOT VERIFIED.**

The L3/L4 labels in this repository are **rubric-based complexity labels** derived from instructions, step counts, constraints, and verifier structure. No multi-model evaluation campaign was run for this release. Do not use these labels for leaderboard ranking or claims of calibrated difficulty. The calibration design (model tiers, strict vs compat separation, attempts, metrics, ceiling-effect checks) is documented in [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md).

**多模型难度校准：未运行 / 未验证。** L3/L4 为基于规则的复杂度标签，不应作为排行榜或多模型排名依据。

---

## License & Citation · 许可与引用

- The demo dataset is licensed for **non-commercial academic research and evaluation** — free to use, **no redistribution or re-release**, **citation required**; commercial use requires a written license. See [`LICENSE`](LICENSE).
- 样例数据集仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- Task content, verifiers, adapters, guard, and documentation are proprietary works of Tuchong AI Lab. Third-party runtime software (Debian packages, LibreOffice, Chromium, XFCE, Thunar, Mousepad, Xpdf, Ristretto, File Roller, p7zip, zip/unzip, Python libraries) remains under its own licenses — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- 任务内容、验证器、适配器、进程守卫与文档为图虫 AI 实验室专有；第三方运行时软件保留其各自许可，详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- The upstream OSWorld harness is external Apache-2.0 software and is not vendored in this repository.

If this dataset supports your research, please cite:

```bibtex
@misc{tuchong-osworld-2026,
  author       = {Tuchong AI Lab},
  title        = {TuChong-OSWorld 3.0: Public Demo Release (v3.0.0)},
  year         = {2026},
  howpublished = {\url{https://github.com/tuchong-ai/TuChong-OSWorld}},
  note         = {Public demo release v3.0.0: 3 OSWorld-compatible GUI tasks with guarded Harbor-native packages, OSWorld task JSONs, deterministic verifiers, and reproducible reference runs}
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

**TuChong-OSWorld 3.0** — Realistic desktop workflows for GUI and computer-use agents, with guarded environments and verifiable outcomes

**面向 GUI / Computer-Use 智能体的真实桌面任务：环境受保护、结果可验证**

</div>
