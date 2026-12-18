# 数据卡（Data Card · 中文版）

> **说明**：本文件是 [`DATA_CARD.md`](DATA_CARD.md) 的中文译本，供中文读者阅读参考。英文原版为权威记录（canonical）；如两版存在出入，以英文版为准。
>
> **Note**: This file is a Chinese translation of [`DATA_CARD.md`](DATA_CARD.md). The English version prevails in case of discrepancy.

## 数据集概览

- **名称**：Tuchong-OSWorld 3.0 — 公开 Demo（`tuchong-ai-lab/tuchong-osworld-demo-v3`）
- **规模**：取自已通过验收的 Tuchong-OSWorld 3.0 最终版本的 3 个任务。
- **格式**：Harbor 原生任务包（`harbor/`）与 OSWorld 兼容任务 JSON + 适配器（`osworld/`）。
- **任务类别**：`libreoffice_calc`（1）、`chrome`（1，本地浏览器 ERP 应用）、`os`（1，桌面 GUI 应用）。
- **应用**：LibreOffice Calc；Chromium + 本地 HarborOps Web 应用；Thunar、Mousepad、Xpdf、Ristretto、File Roller。
- **任务类型**：电子表格对账；浏览器 ERP 异常订单处理（含旁路记录不变量与交接邮件）；桌面收件箱分拣归档（含重复文件处理、压缩包创建与 CSV 报告）。
- **环境**：共享 Debian bookworm 桌面基础镜像（`osworld-v3-base:1.0.0`）加三个任务镜像，基于钉定的 `debian:bookworm-slim` digest 与固定 Debian 快照 `20261215T000000Z` 构建。验证架构：`linux/arm64`。
- **验证器**：固定检查清单的 Python 验证器，共 156 项检查（87 / 48 / 21），仅当全部检查通过时 `reward = 1.0`。
- **来源**：任务、测试数据、验证器、进程守卫与适配器均由图虫 AI 实验室（Tuchong AI Lab）原创；任务素材由代码生成，不含第三方创意内容。
- **许可**：Tuchong-OSWorld 3.0 公开 Demo 数据集许可——免费用于非商业学术研究与评估，不得再分发，须规范引用；商业用途需另行书面授权。
- **发布**：tag `v3.0.0`，2026-12-18。

## 任务清单

| Task ID | 任务 | 类别 | 难度（规则标注） | 验证器检查数 | 预计动作数 | OSWorld UUID |
|---|---|---|---|---:|---:|---|
| `task_01` | 供应商账本对账（Vendor Ledger Reconciliation） | `libreoffice_calc` | L3 | 87（84 目标 / 3 不变量） | 70 | `225cdfa1-318a-5b95-881d-6fac622f0b96` |
| `task_03` | HarborOps 异常订单处理（Order Exception Resolution） | `chrome` | L4 | 48（25 目标 / 23 不变量） | 80 | `7847b4cd-67e2-5919-ae0c-c4b79bbd379b` |
| `task_05` | 收件箱分拣与归档（Inbox Triage and Archive） | `os` | L3 | 21（20 目标 / 1 不变量） | 90 | `917728c9-d6f6-53cb-9f3d-77e60376889a` |

每个任务的摘要、路径、摘要哈希及 Oracle/NOP 结果见 `INDEX.jsonl`。

## 公开 Demo 与完整基准的边界

完整 Tuchong-OSWorld 3.0 共包含 **5 个任务、4 个应用类别、252 项固定验证检查**（难度标注 L3 ×3、L4 ×2）。本仓库公开其中 **3 个任务** 作为 Demo——覆盖 LibreOffice Calc、浏览器 ERP 与桌面文件管理场景，共 156 项检查——其余任务、扩展商业材料与定制数据服务保留为商业授权内容。

### 筛选标准

公开任务从已验收的 3.0 最终版本中独立筛选，而非按目录顺序抽取：

- 任务目标清晰，外部用户容易理解；
- 环境可独立运行、依赖完整；
- 验证器确定且经过独立验证；
- Oracle/NOP 结果可复现；
- 多步骤 GUI 操作且包含真实约束推理，而非简单点击；
- 覆盖不同应用族与操作场景；
- 不存在已知安全、版权或数据泄漏问题。

公开 Demo 未对任务做任何简化或降质：指令、验证器、期望值、golden 夹具与判分逻辑均与 3.0 验收版本一致。

## 评测协议边界

- 每个验证器声明固定的命名检查列表，仅当 `checks_passed == checks_total` 时 `reward = 1.0`，否则 `reward = 0.0`；不设部分得分奖励（`partial_score` 仅用于诊断）。
- 验证器采用 fail-closed 策略：产物缺失、损坏或不可读时返回 `reward = 0.0` 且不崩溃。
- Harbor 中验证器运行在独立容器（`[verifier] environment_mode = "separate"`），针对收集到的产物评分。
- OSWorld 中 `osw_task_verifier` 指标解包产物包并在宿主机子进程中调用同一份 `verify.py`，设置 `ARTIFACT_ROOT` 与 `VERIFIER_DIR`。
- 两种格式使用相同的任务镜像、指令、验证器文件与成功条件；隔离运行下 Oracle/NOP 的奖励与检查计数完全一致。
- 独立变异矩阵（Oracle、NOP、正/负向变异、矛盾、否定、重复、缺失、多余、跨文件不一致、对抗性损坏输入、回归）由测试用例声明期望奖励，不依赖验证器自证。

## 发布验证证据

在原生 `linux/arm64` Docker 主机上基于本公开仓库内容重新验证（Harbor 0.27.0，OSWorld commit `824274da...`）：

| 检查项 | 结果 |
|---|---|
| Harbor Oracle / NOP（全部三个任务） | Oracle 1.0（87/87、48/48、21/21）；NOP 0.0（3/87、23/48、1/21） |
| 官方 OSWorld `DesktopEnv` Oracle / NOP | 三个任务的奖励与检查计数均与 Harbor 一致 |
| 双格式指令 / UUID / 产物一致性 | PASS |
| 验证器变异矩阵（公开 Demo 任务） | 63/63 用例 PASS（task_01 18、task_03 29、task_05 16） |
| 进程守卫安全矩阵 | 14/14 PASS |
| GUI / PyAutoGUI 行为矩阵 | 12/12 PASS |
| 数据集完整性（`tools/verify_dataset.py`） | ALL PASS |
| `CHECKSUMS.sha256` 校验 | 全部载荷文件通过 |

详细结果与遗留风险见 Release 说明与包内文档。

## 进程守卫与安全边界

受保护的桌面应用以 `oai` 身份在 `desktop_guard.py` 下运行（Landlock 文件/执行/TCP 规则 + seccomp `SECCOMP_RET_TRACE` 执行中介，ptrace 监督与基于 tracee 视角 `openat2` inode 解析），按应用配置允许列表，并使用隔离的 Python 启动参数（`-I -S -B`）。

OSWorld 适配器默认处于 **strict** 模式：模型动作仅限受保护的 Python `pyautogui` 命令；bash/shell/非 Python 请求返回 HTTP 403。设置 `OSWORLD_ADAPTER_ALLOW_BASH=1` 可启用兼容模式以支持官方 bash 类 Agent，该模式明确**不是 GUI-only**。

残余边界与范围外威胁详见 [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md)。

## 环境与可复现性

- 基础镜像：`debian:bookworm-slim@sha256:e67eeead...`，固定 Debian 快照 `20261215T000000Z`；最小 XFCE 会话（仅 xfwm4）、Xvfb、xdotool、wmctrl、scrot、Python 3.11、Pillow、DejaVu 字体。
- 任务镜像：`osw-v3-task_01:latest`（LibreOffice Calc + openpyxl）、`osw-v3-task_03:latest`（Chromium + HarborOps 应用）、`osw-v3-task_05:latest`（Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip + reportlab）。
- 验证器镜像：钉定 `python:3.12-slim` digest + 固定版本 PyPI 包（`openpyxl==3.1.5`、`pypdf==5.1.0`）。
- 初始状态由 root 执行的 `init_state.py` 确定性生成（固定 zip 时间戳与文档元数据）。
- 预构建 arm64 镜像归档作为 GitHub Release 资产发布；源码构建使用 `harbor/build.sh`（需要访问固定 Debian 快照与验证器 pip 依赖）。
- `tools/verify_dataset.py` 校验 bundle/index/checksum/任务/OSWorld 一致性；`CHECKSUMS.sha256` 覆盖全部载荷文件与镜像归档。

## 字段与泄漏边界

- 暴露给 Agent 的提示仅为 `harbor/tasks/<dir>/instruction.md`（与 OSWorld 任务 JSON 中的 `instruction` 完全一致）；评测时不要把其他任务文件输入模型。
- 含答案或位于验证器侧的文件不会进入 Agent 的任务容器：`tests/verify.py`、`tests/expected.json`、`tests/golden/`、`solution/solve.sh` 保留在验证器/宿主机侧；`tests/` 仅由独立验证器容器或宿主机侧指标使用。
- 任务镜像内的 `environment/init_state.py` 与任务应用为 root 所有（`700`）；Agent 以 `oai` 身份运行。
- `INDEX.jsonl` 与 `bundle.json` 中的元数据和摘要供评测工具使用，不建议作为模型输入。

## 难度校准披露

**多模型难度校准：未运行 / 未验证。** L3/L4 为基于规则的复杂度标签。在完成校准实验（设计见 [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)）之前，不应将其用于排行榜或多模型排名结论。

## 许可与第三方内容

- 任务内容、验证器、适配器、守卫与文档：图虫 AI 实验室专有；公开 Demo 仅授权非商业学术研究与评估使用（详见 `LICENSE`）。
- 第三方运行时软件（Debian 软件包、LibreOffice、Chromium、XFCE、Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip、Python 库）保留其各自许可，详见 `THIRD_PARTY_NOTICES.md`。
- 上游 OSWorld harness 为外部 Apache-2.0 软件，未内置于本仓库。

## 已知局限

详见 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)。主要事项：

- 受保护运行时仅在 `linux/arm64` 验证；原生 `x86_64` **未认证**。
- 未运行多模型难度校准。
- OSWorld 适配器 strict 模式仅支持 Python-pyautogui Agent；compat bash 模式不是 GUI-only。
- 原生上游 `run.py` 无法直接加载本 Demo 的扁平目录布局，需使用 `osworld/adapter/run_task.py`。
- Oracle 参考解为程序化实现，不是逐点击 GUI 轨迹。
- PyAutoGUI `locate*` 仅支持精确模板匹配。
- 本 Demo 为 3 任务子集，不代表完整基准的任务分布。
