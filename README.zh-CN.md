<div align="center">

# TuChong-OSWorld

**面向真实桌面环境的 GUI / Computer-Use 智能体评测基准：任务可执行、环境受保护、结果可验证**

**An OSWorld-compatible GUI and computer-use benchmark with executable desktop tasks, guarded environments, and verifiable outcomes**

[![Demo Tasks](https://img.shields.io/badge/Demo_Bundle-3_Tasks-3B82F6?style=flat-square)](#任务覆盖--task-coverage)
[![Categories](https://img.shields.io/badge/Applications-Calc_%C2%B7_Browser_%C2%B7_OS-10B981?style=flat-square)](#任务覆盖--task-coverage)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-156_Fixed-8B5CF6?style=flat-square)](#质量与评测--quality--evaluation)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#可复现性--reproducibility)
[![Release](https://img.shields.io/badge/Release-v3.0.0-6B7280?style=flat-square)](https://github.com/tuchong-ai/TuChong-OSWorld/releases/tag/v3.0.0)
[![Access](https://img.shields.io/badge/Access-Demo_Free_%C2%B7_Full_by_License-EF4444?style=flat-square)](#数据获取--data-access)

<p>
  <a href="#数据集概览--dataset-overview">概览</a> ·
  <a href="#公开样例--public-demo">公开样例</a> ·
  <a href="#任务覆盖--task-coverage">任务</a> ·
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

本仓库发布 **Tuchong-OSWorld 3.0 的公开 Demo（`v3.0.0`）**：从已验收的 3.0 最终版本中精选 **3 个任务**，覆盖 3 个应用类别，共 **156 项固定验证检查**。公开 Demo 免费供非商业学术研究与评估使用；完整 Tuchong-OSWorld 3.0 基准（**5 个任务、4 个类别、252 项检查**）、更多应用场景与定制数据服务通过商业授权提供，详见 [数据获取](#数据获取--data-access)。

> **版本说明**：Tuchong-OSWorld 3.0 为本次公开发布版本；任务内容、验证器与判分逻辑均来自已验收的 3.0 产物，仅针对公开仓库调整了目录结构与包装元数据（见 [`CHANGELOG.md`](CHANGELOG.md)）。

---

## 公开样例 · Public Demo

本仓库**不是**完整数据集，而是经过独立筛选、可独立运行的子集：

- **公开内容**：3 个完整任务（Harbor 原生与 OSWorld 兼容双格式）、共享受保护桌面基础环境、初始化脚本、Oracle 参考解、验证器、期望值文件及文档。
- **未公开内容**：5 任务完整基准中的其余任务、扩展评测/审计材料及定制数据；完整基准任务清单与私有任务内容不在本仓库披露。
- **未做降质**：指令、环境、验证器、期望值、golden 夹具与判分逻辑均与 3.0 验收版本一致。

---

## 任务覆盖 · Task Coverage

| Task ID | 任务 | 类别 · 应用 | 任务类型 | 难度¹ | 验证器 | Oracle / NOP |
|---|---|---|---|---|---:|---:|
| `task_01` | 供应商账本对账 | `libreoffice_calc` · LibreOffice Calc | 电子表格对账 | L3 | 87 项检查 | 1.0 / 0.0 |
| `task_03` | HarborOps 异常订单处理 | `chrome` · Chromium + 本地 ERP 应用 | 浏览器 ERP 异常处理 | L4 | 48 项检查 | 1.0 / 0.0 |
| `task_05` | 收件箱分拣与归档 | `os` · Thunar / Mousepad / Xpdf / Ristretto / File Roller | 桌面文件分拣与归档 | L3 | 21 项检查 | 1.0 / 0.0 |

> ¹ 难度为**基于规则的复杂度标签**，并非多模型校准结果；本版本**未**运行多模型难度校准，详见 [难度校准披露](#难度校准披露--difficulty-calibration-disclosure)。

**任务要点**

- **`task_01` — 供应商账本对账**：在 LibreOffice Calc 中处理 12 行、四种货币的供应商账本：按 FX Rates 表换算并保留两位小数，标记相同 Vendor + Invoice # 的重复记录，创建按部门字母顺序排列、含 `TOTAL` 行与柱状图的 `Reconciliation` 工作表；保存审阅副本并导出完整工作簿 PDF，保持原始文件不变。
- **`task_03` — HarborOps 异常订单处理**：在本地 HarborOps Web 应用中结合客户备注、库存记录与计费政策处理三个异常订单：修正地址、替换缺货商品、取消重复扣费订单并填写原因、严格保持无关记录不变，并发送列出各订单最终状态与金额的交接邮件。
- **`task_05` — 收件箱分拣与归档**：仅使用桌面 GUI 应用，按照桌面政策对收件箱中 8 个混合条目分类、重命名、归档，分离逐字节相同的重复文件，创建报告压缩包并生成排序 CSV 清单；所有应用运行在严格 GUI-only 进程守卫之下。

---

## 数据集统计 · Dataset Statistics

| 指标 | 公开 Demo（本仓库） | 完整 Tuchong-OSWorld 3.0（授权获取） |
|---|---:|---:|
| 任务数 | 3 | 5 |
| 应用类别 | 3（`libreoffice_calc`、`chrome`、`os`） | 4 |
| 固定验证检查数 | 156（129 目标 / 27 不变量） | 252 |
| 预计 GUI 动作数 | 240 | 380 |
| 难度标签（规则标注） | L3 ×2、L4 ×1 | L3 ×3、L4 ×2 |
| 数据格式 | Harbor 原生 + OSWorld 兼容 | Harbor 原生 + OSWorld 兼容 |
| 已验证运行架构 | `linux/arm64` | `linux/arm64` |
| Docker 镜像 | 1 基础 + 3 任务镜像 | 1 基础 + 5 任务镜像 |
| 许可 | Demo 许可（学术免费） | 书面商业授权 |

逐任务元数据、摘要哈希与 Oracle/NOP 结果见 [`INDEX.jsonl`](INDEX.jsonl)；机器可读清单见 [`bundle.json`](bundle.json)。

---

## 仓库结构 · Repository Layout

```text
TuChong-OSWorld/
├── README.md / README.zh-CN.md   # 英文 / 中文说明
├── LICENSE / NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # 引用元数据
├── DATA_CARD.md / DATA_CARD.zh-CN.md  # 数据卡（英文原版 / 中文译本）
├── INDEX.jsonl                   # 任务索引（3 条）
├── bundle.json                   # 机器可读数据包清单
├── CHECKSUMS.sha256              # SHA-256 校验和
├── CHANGELOG.md
├── assets/                       # 仓库资源
├── tools/verify_dataset.py       # 完整性校验脚本
├── docs/                         # 格式、安全、验证器、环境、校准、局限文档
├── images/
│   ├── images.jsonl              # 镜像清单
│   └── README.md
├── harbor/                       # Harbor 原生包
│   ├── build.sh                  # 构建基础镜像与任务镜像
│   ├── dataset.toml              # 数据集清单（含任务树摘要）
│   ├── common/                   # 共享受保护桌面基础环境
│   └── tasks/
│       ├── task_01_vendor_reconciliation/
│       ├── task_03_order_exceptions/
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
- 验证器镜像（`python:3.12-slim` + 固定版本 `openpyxl`/`pypdf`）首次运行时构建，需要访问 PyPI（或本地已有镜像缓存）。

**Release 资产**（`v3.0.0`）

| 资产 | 大小 | SHA-256 |
|---|---|---|
| `TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst` — 预构建 arm64 镜像（基础 + 3 个任务） | 422,385,845 字节（约 403 MiB） | `d0a61891e73a39938647ce1e487c920b0142094285faf5a3d463c3c56f37ae5b` |
| `TuChong-OSWorld-v3.0.0-demo.tar.zst` — 仓库 + 镜像一站式完整包 | 见 Release 说明 | 见 Release 说明 |

```bash
# 1) 克隆仓库
git clone https://github.com/tuchong-ai/TuChong-OSWorld.git
cd TuChong-OSWorld

# 2) 下载预构建 arm64 镜像包到 images/
gh release download v3.0.0 \
  -R tuchong-ai/TuChong-OSWorld \
  -O images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst \
  TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst
# 或
curl -L -o images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-OSWorld/releases/download/v3.0.0/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst

# 3) 校验完整性
shasum -a 256 -c CHECKSUMS.sha256
python3 tools/verify_dataset.py .

# 4) 加载四个 Docker 镜像
zstd -d images/TuChong-OSWorld-v3.0.0-demo-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar && rm /tmp/tuchong-osworld-images.tar

# 备选：从源码构建（需访问 snapshot.debian.org）
# (cd harbor && bash build.sh)

# 5) Harbor 原生参考运行
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
# 预期：oracle reward 1.0（87/87 检查），nop reward 0.0（3/87）
# 对 harbor/tasks/task_03_order_exceptions 与 harbor/tasks/task_05_inbox_triage 重复上述命令

# 6) 通过官方 OSWorld harness 运行 OSWorld 兼容格式
git clone https://github.com/xlang-ai/OSWorld.git /path/to/OSWorld
(cd /path/to/OSWorld && git checkout 824274da89357f35f0be3d2dcb5c1f568c0ebf80)
# 在当前 Python 环境安装 OSWorld 依赖（见 docs/OSWORLD_FORMAT.md）
export OSWORLD_DIR=/path/to/OSWorld
PYTHONPATH=osworld python3 osworld/adapter/run_task.py \
  --task task_01 --mode oracle --out runs/osworld_task_01_oracle \
  --osworld-dir "$OSWORLD_DIR"
# 预期：result.json status 为 "ok"，reward 1.0
```

**一站式完整包** `TuChong-OSWorld-v3.0.0-demo.tar.zst`（Release 资产）包含本仓库 `v3.0.0` 全部内容及镜像归档，解压后开箱即可通过 `CHECKSUMS.sha256` 校验全部文件。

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
| `solution/solve.sh` | 程序化 Oracle 参考解（可信，非 GUI 轨迹）。 |
| `tests/verify.py` | 固定检查清单验证器；全部检查通过才 `reward = 1.0`。 |
| `tests/expected.json` | 验证器使用的期望事实/值。 |
| `tests/golden/` | 逐字节 golden 夹具（`task_05`）。 |
| `tests/test.sh`、`tests/Dockerfile` | Harbor 独立验证器运行脚本与固定依赖镜像。 |

完整说明与摘要哈希见 [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) 与 [`INDEX.jsonl`](INDEX.jsonl)。

---

## Harbor 格式 · Harbor Format

`harbor/` 为 Harbor 原生数据集：

```bash
cd harbor && bash build.sh        # 构建基础镜像与三个任务镜像（或 docker load 预构建归档）
cd ..
harbor lint harbor/tasks/task_01_vendor_reconciliation
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle --job-name demo_oracle_t01 --yes
harbor run -p harbor/tasks/task_01_vendor_reconciliation -a nop    --job-name demo_nop_t01    --yes
```

- 任务 schema `1.4`，已在 Harbor `0.27.0` 上验证。
- `[verifier] environment_mode = "separate"`：验证器在独立容器中针对收集到的产物运行。
- `[environment].docker_image` 指向预构建任务镜像标签；需先执行 `harbor/build.sh` 或 `docker load` Release 镜像归档。
- `harbor/dataset.toml` 列出 Demo 任务及其任务树摘要。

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

详见 [`osworld/README.md`](osworld/README.md) 与 [`docs/OSWORLD_FORMAT.md`](docs/OSWORLD_FORMAT.md)。

---

## 质量与评测 · Quality & Evaluation

| 门禁 | 结果 |
|---|---|
| 固定检查清单验证器 | 3 个任务共 156 项检查（87 / 48 / 21）；全部通过才 1.0；产物缺失/损坏 fail-closed |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0（全部检查通过），3/3 NOP = 0.0 |
| 官方 OSWorld `DesktopEnv` Oracle / NOP | 3/3 Oracle = 1.0，3/3 NOP = 0.0；奖励与检查计数与 Harbor 完全一致 |
| 双格式一致性 | 任务数、UUID、指令、镜像、验证器、产物路径与评分一致 |
| 验证器变异矩阵 | Demo 任务 63/63 独立用例 PASS（Oracle、NOP、正/负向变异、矛盾、否定、重复、缺失、多余、对抗性损坏输入、回归） |
| 进程守卫安全 | 守卫矩阵 14/14 PASS——启动钩子隔离、loader/procfs 别名、TOCTOU、系统调用拒绝、dispatcher 对端认证、D-Bus 激活阻断 |
| GUI / PyAutoGUI 行为 | 12/12 PASS——通过 strict 适配器与 shim 触发真实 X11 状态变化 |
| 数据集完整性 | `tools/verify_dataset.py` ALL PASS；`CHECKSUMS.sha256` 覆盖全部载荷文件与镜像归档 |
| 安全 / 许可扫描 | 无凭据、主机路径、内部 URL 或内置第三方创意素材 |

**验证器设计**：每项检查均有名称且相互独立；期望值保存在 `tests/expected.json` 与 golden 夹具中；验证器结构化解析工作簿/PDF/DOCX/状态/压缩包内容，必要时应用语义规则（如 `task_03` 的肯定式重复扣费原因与邮件否定/矛盾检测），并拒绝重复、多余行/列/记录、缺失项、跨文件不一致及旁路状态被修改。

**进程守卫**：任务应用以 `oai` 身份在 `harbor/common/desktop_guard.py` 下运行：Landlock 文件/执行/TCP 规则、seccomp `SECCOMP_RET_TRACE` 执行中介 + ptrace 监督 + tracee 视角 `openat2` inode 解析、按应用允许列表、隔离 Python 启动（`-I -S -B`）。`task_05` 采用严格 GUI-only 边界，含原生压缩插件 helper 与对端认证 dispatcher。详见 [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md)。

完整验证器规格见 [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md)；方法论与披露见 [`DATA_CARD.zh-CN.md`](DATA_CARD.zh-CN.md)。

---

## 可复现性 · Reproducibility

- **钉定基础镜像**：`debian:bookworm-slim@sha256:e67eeead...`（任务镜像）与 `python:3.12-slim@sha256:5b5fe8...`（验证器镜像）；固定 Debian 快照 `20261215T000000Z`；验证器包版本钉定（`openpyxl==3.1.5`、`pypdf==5.1.0`）。
- **确定性初始状态**：root 执行的 `init_state.py` 以固定 zip 时间戳与元数据生成素材。
- **钉定镜像**：预构建 arm64 镜像作为 Release 资产发布，SHA-256 记录于 `CHECKSUMS.sha256`；`images/images.jsonl` 记录镜像 ID 与大小。
- **摘要哈希**：`INDEX.jsonl` 记录指令、环境树、验证器与期望值 SHA-256；`harbor/dataset.toml` 记录任务树摘要。
- **自检**：`python3 tools/verify_dataset.py .` 校验 bundle、索引、任务/OSWorld 一致性、摘要与校验和。
- **参考运行**：三个任务在 Harbor 与官方 OSWorld `DesktopEnv` 上均为 Oracle 1.0 / NOP 0.0，检查计数一致。
- **架构**：运行时验证在原生 `linux/arm64` 完成；原生 `x86_64` 受保护运行时**未认证**，详见 [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md)。

---

## 数据获取 · Data Access

本仓库的公开 Demo 免费供**非商业学术研究与评估**使用；完整 Tuchong-OSWorld 3.0 基准的学术与商业用途均需付费书面授权。

| 数据层级 | 学术研究 | 商业用途 |
|---|---|---|
| **公开样例（Public Demo）** | 按 Demo 许可免费下载 | 联系获取商业授权 |
| **完整基准（Full Benchmark）** | 付费授权 | 付费授权 |
| **定制数据（Custom Dataset）** | 单独沟通 | 定制商业报价 |

**完整基准内容**

- Tuchong-OSWorld 3.0 全部 5 个任务、4 个应用类别、252 项固定验证检查（含本仓库公开的 3 个任务及未公开的额外任务）。
- Harbor 原生与 OSWorld 兼容双格式交付、钉定任务镜像、Oracle/NOP 参考产物及发布审计文档。
- 定制任务开发、更多应用场景、私有评测环境与客户 Agent harness 适配。

**申请方式**：发送邮件，注明姓名、所属机构、职位、用途（学术 / 商业）与目标数据集；团队审核后回复授权条款与报价。详见 [联系方式](#联系方式--contact)。

---

## 难度校准披露 · Difficulty Calibration Disclosure

**多模型难度校准：未运行 / 未验证。**

本仓库的 L3/L4 标签为**基于规则的复杂度标签**，依据指令、步骤数、约束与验证器结构推导；本次发布未运行多模型评测。不应将其用于排行榜或多模型排名结论。校准设计（模型分层、strict/compat 分离、重复次数、指标、天花板效应检查）见 [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)。

---

## 许可与引用 · License & Citation

- 样例数据集仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- 任务内容、验证器、适配器、进程守卫与文档为图虫 AI 实验室专有；第三方运行时软件（Debian 软件包、LibreOffice、Chromium、XFCE、Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip、Python 库）保留其各自许可，详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- 上游 OSWorld harness 为外部 Apache-2.0 软件，未内置于本仓库。

如本数据集对你的研究有帮助，请引用：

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

## 联系方式 · Contact

| 渠道 | 联系方式 |
|---|---|
| 📧 **邮箱** | <a href="mailto:&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;">&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;</a> |
| 🌐 **AIGC 数据平台** | [stock.tuchong.com/landing-page/aigc](https://stock.tuchong.com/landing-page/aigc?source=tc_pc_home) |
| 🏢 **组织** | [github.com/tuchong-ai](https://github.com/tuchong-ai) |

如果需要更大规模的任务数据、更多应用场景、定制化 Benchmark 环境或完整数据集商业授权，可联系图虫 AI 实验室。

---

<div align="center">

**TuChong-OSWorld 3.0** — 面向 GUI / Computer-Use 智能体的真实桌面任务：环境受保护、结果可验证

**Realistic desktop workflows for GUI and computer-use agents, with guarded environments and verifiable outcomes**

</div>
