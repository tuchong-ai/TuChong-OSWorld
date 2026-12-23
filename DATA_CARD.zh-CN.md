# 数据卡（Data Card · 中文版）

> **说明**：本文件是 [`DATA_CARD.md`](DATA_CARD.md) 的中文译本，供中文读者阅读参考。英文原版为权威记录（canonical）；如两版存在出入，以英文版为准。

## 数据集概览

- **名称**：Tuchong-OSWorld 3.2.0 — 公开版本（`tuchong-ai-lab/tuchong-osworld-demo-v3`）
- **规模**：已验收 Tuchong-OSWorld 3.0.0 的全部 5 个任务（任务包版本保持 `3.0.0`）；v3.1.0 **16 条历史真实模型轨迹**（**3 条成功**、**13 条模型失败**，2,232 张 WebP 截图）；以及 v3.2.0 **录屏运行数据集**：**5 条完整连续 GUI 操作录屏**与 **5 条同步轨迹**（546 步、539 张截图、2895.0 秒 MP4、129.2 MB；4 成功 / 1 完成）。
- **格式**：Harbor 原生任务包（`harbor/`）、OSWorld 兼容任务 JSON + 适配器（`osworld/`）、历史轨迹数据集（`trajectories/`）与录屏运行数据集（`recordings/`；H.264 MP4 + ATIF 轨迹 + 对齐 JSON）。
- **任务类别**：`libreoffice_calc`（1）、`libreoffice_writer`（1）、`chrome`（2）、`os`（1）。
- **应用**：LibreOffice Calc；LibreOffice Writer + Mousepad；Chromium + 本地 HarborOps 应用；Chromium + 本地 ScheduleHub 应用；Thunar、Mousepad、Xpdf、Ristretto、File Roller。
- **任务类型**：电子表格对账；政策驱动的复盘文档撰写；浏览器 ERP 异常订单处理（含旁路记录不变量与交接邮件）；跨时区工作坊约束排程；桌面收件箱分拣归档（含重复文件处理、压缩包创建与 CSV 报告）。
- **环境**：共享 Debian bookworm 桌面基础镜像（`osworld-v3-base:1.0.0`）加五个任务镜像，基于钉定的 `debian:bookworm-slim` digest 与固定 Debian 快照 `20261215T000000Z` 构建。验证架构：`linux/arm64`。
- **验证器**：固定检查清单的 Python 验证器，共 252 项检查（87 / 70 / 48 / 26 / 21），仅当全部检查通过时 `reward = 1.0`。
- **来源**：任务、测试数据、验证器、进程守卫、适配器与轨迹均由图虫 AI 实验室（Tuchong AI Lab）原创/产出；任务素材由代码生成，不含第三方创意内容。
- **许可**：Tuchong-OSWorld 3.0 Public Demo Dataset License——免费用于非商业学术研究与评估，不得再分发，须规范引用；商业用途需另行书面授权。
- **发布**：tag `v3.2.0`（录屏数据发布版本），2026-12-22；任务包版本 `3.0.0`；此前版本 tag `v3.1.0`（公开任务 + 历史轨迹），2026-12-18。

## 任务清单

| Task ID | 任务 | 类别 | 难度（规则标注） | 验证器检查数 | 预计动作数 | OSWorld UUID | 成功轨迹 | 失败轨迹 |
|---|---|---|---|---|---:|---|---:|---:|
| `task_01` | 供应商账本对账（Vendor Ledger Reconciliation） | `libreoffice_calc` | L3 | 87（84 目标 / 3 不变量） | 70 | `225cdfa1-318a-5b95-881d-6fac622f0b96` | 0 | 6 |
| `task_02` | 事故复盘定稿（Incident Postmortem Finalization） | `libreoffice_writer` | L3 | 70（70 目标 / 0 不变量） | 80 | `c037cce0-c8c0-5a91-ba79-0a44aa9de220` | 0 | 3 |
| `task_03` | HarborOps 异常订单处理（Order Exception Resolution） | `chrome` | L4 | 48（25 目标 / 23 不变量） | 80 | `7847b4cd-67e2-5919-ae0c-c4b79bbd379b` | 1 | 0 |
| `task_04` | 工作坊日程安排（Workshop Scheduling） | `chrome` | L4 | 26（15 目标 / 11 不变量） | 60 | `b7844d65-5251-5704-b035-392392c6a03a` | 1 | 0 |
| `task_05` | 收件箱分拣与归档（Inbox Triage and Archive） | `os` | L3 | 21（20 目标 / 1 不变量） | 90 | `917728c9-d6f6-53cb-9f3d-77e60376889a` | 1 | 4 |

每个任务的摘要、路径、摘要哈希及 Oracle/NOP 结果见 `INDEX.jsonl`；轨迹索引与文件哈希见 `trajectories/MANIFEST.json`。

## 轨迹数据集

- **成功轨迹**：完成运行且官方评分 `reward=1.0`（全部固定验证器检查通过）的轨迹。
- **模型失败轨迹**：完成运行、评分有效（`reward_valid=true`，无环境异常）且 `reward<1.0` 由模型自身输出或行为导致的轨迹；环境/工具故障、中止运行与验证器误判不计入。
- **数量**：`task_01` 0 成功 / 6 失败；`task_02` 0 / 3；`task_03` 1 / 0；`task_04` 1 / 0；`task_05` 1 / 4；合计 **3 条成功 / 13 条模型失败 / 16 条轨迹**，**2,232 张截图**。
- **目录**：`trajectories/task_0X/{success,failed/<attempt_label>}/`；每次尝试包含 `trajectory.json`（ATIF JSON）、`screenshot_*.webp`、`verifier/`、`artifacts/`、`final_answer.txt` 与 `summary.json`；记录的失败尝试还包含 `episodes/` 提示/响应日志。OSWorld 任务 JSON 的 `trajectory` 字段指向对应 `trajectories/task_0X` 目录。
- **来源配置**：Harbor 0.27.0，agent `computer-1` v1.0.0，模型 `anthropic/deepseek-v4.1-flash`（`anthropic_messages`），启用截图，1280×800，temperature 0.7，未显式设置 `reasoning_effort`/thinking budget。字段说明与使用示例见 `trajectories/README.md` 与 `docs/TRAJECTORY_FORMAT.md`。


## 录屏运行（v3.2.0）

- **内容**：`recordings/task_0X/` 下每个任务一条完整连续采集的真实 GUI 运行：`recording.mp4`（完整操作录屏）、`trajectory.json`（同一次 trial 的原始 ATIF-v1.8 轨迹）、`screenshot_*.webp`、`alignment.json`、`alignment_verification.json`、`recording_metadata.json`、`summary.json`、`verifier/` 与 `artifacts/`。
- **结果**：4/5 条录屏运行取得官方 `reward=1.0`，其余 1 条作为完成的非成功运行如实保留；逐任务：task_01 reward 0.00（86/87）; task_02 reward 1.00（70/70）; task_03 reward 1.00（48/48）; task_04 reward 1.00（26/26）; task_05 reward 1.00（21/21）。
- **`task_01` 结果说明**：完成的非成功 trial（86/87）；唯一失败项为 `pdf_has_transactions_header`，因模型导出的 PDF 事务表头在 J 列截断（`Amount (UDuplicate?`）。5 次完整录制重试均复现该模型能力限制（最佳 86/87，另见 84/87 与 59/87）；打包样本为其中一次最佳完整录制，不声称成功；录屏、轨迹、验证器结果与产物来自同一次 trial。
- **视频**：1280×800、目标 15 fps、H.264（yuv420p）、绘制鼠标指针、无音轨；共 2895.0 秒、129.2 MB MP4。
- **采集方式**：容器内 `ffmpeg -f x11grab` 对真实 Xvfb `:1` 桌面连续采集，从 GUI 初始化（agent 第一轮之前）直至 Harbor 关闭任务容器；原始分片 MP4 保留在仓库外，发布 MP4 为无损流拷贝封装或在超限时按 `summary.json` 记录的单次转码生成。仅录屏叠加层在完全相同的 v3.1.0 任务镜像上增加 `ffmpeg` 与录屏器；任务逻辑、初始状态、守卫、验证器、期望值与产物均未改变。
- **对齐**：基于 `recording_metadata.json` 的 UTC 挂钟锚点，`video_offset = step_timestamp − recording_start_epoch`，声明容差 ±2 秒，并为每个动作给出 `action_window_seconds` 窗口（ATIF 步骤时间戳记录于动作执行与动作后截图之后）。独立 0.5 秒帧-截图校验见各任务 `alignment_verification.json`；最终视频帧与最终观测截图已比对。
- **来源配置**：Harbor 0.27.0、`computer-1` v1.0.0、`anthropic/deepseek-v4.1-flash`（`anthropic_messages`）、1280×800、temperature 0.7、max_turns 360、单并发；任务包版本 3.0.0（未变）。
- **机器可读索引**：`recordings/MANIFEST.json`；格式与用法见 `docs/RECORDING_FORMAT.md` 与 `recordings/README.md`。

## 公开版本与范围

本公开版本包含 Tuchong-OSWorld 3.0.0 的全部五个任务、上述 v3.1.0 历史轨迹数据集及 v3.2.0 录屏运行数据集，提供 Harbor 原生与 OSWorld 兼容双格式任务包、共享受保护运行时、初始化脚本、Oracle 参考解、验证器、期望值文件及文档。内部发布审计/验证档案、私有评测基础设施与定制数据服务不在本仓库内。

公开版本未对任务做任何简化或降质：指令、环境、验证器、期望值、golden 夹具与判分逻辑均与已验收 3.0 版本一致。任务包版本保持 `3.0.0`；`v3.1.0` 新增其余两个任务的公开打包与轨迹数据集。

## 评测协议边界

- 每个验证器声明固定的命名检查列表，仅当 `checks_passed == checks_total` 时 `reward = 1.0`，否则 `reward = 0.0`；不设部分得分奖励（`partial_score` 仅用于诊断）。
- 验证器采用 fail-closed 策略：产物缺失、损坏或不可读时返回 `reward = 0.0` 且不崩溃。
- Harbor 中验证器运行在独立容器（`[verifier] environment_mode = "separate"`），针对收集到的产物评分。
- OSWorld 中 `osw_task_verifier` 指标解包产物包并在宿主机子进程中调用同一份 `verify.py`，设置 `ARTIFACT_ROOT` 与 `VERIFIER_DIR`。
- 两种格式使用相同的任务镜像、指令、验证器文件与成功条件；隔离运行下 Oracle/NOP 的奖励与检查计数完全一致。
- 独立变异矩阵（Oracle、NOP、正/负向变异、矛盾、否定、重复、缺失、多余、跨文件不一致、对抗性损坏输入、回归）由测试用例声明期望奖励，不依赖验证器自证。
- 轨迹成功/失败标签来自同一套验证器结果；轨迹集合为单模型探索性采集，不是多模型难度校准。

## 发布验证证据

在原生 `linux/arm64` Docker 主机上验证（Harbor 0.27.0，OSWorld commit `824274da89357f35f0be3d2dcb5c1f568c0ebf80`）：

| 检查项 | 结果 |
|---|---|
| Harbor Oracle / NOP（全部五个任务） | 5/5 Oracle = 1.0（87/87、70/70、48/48、26/26、21/21）；5/5 NOP = 0.0（3/87、0/70、23/48、11/26、1/21） |
| 官方 OSWorld `DesktopEnv` Oracle / NOP | 五个任务的奖励与检查计数均与 Harbor 一致 |
| 双格式指令 / UUID / 产物一致性 | PASS |
| 验证器变异矩阵 | 104/104 用例 PASS（task_01 18、task_02 25、task_03 29、task_04 16、task_05 16） |
| 进程守卫安全矩阵 | 14/14 PASS |
| GUI / PyAutoGUI 行为矩阵 | 12/12 PASS |
| 数据集完整性（`tools/verify_dataset.py`） | ALL PASS（任务 + 轨迹 + 校验和） |
| 轨迹数据集 | 3 成功 / 13 模型失败 / 16 总计；数量、路径、检查结果、ATIF 与 2,232 张 WebP 截图均校验通过（2,216 条观测引用 + 16 张初始截图） |
| 录屏运行（v3.2.0） | 5 条录屏 trial（4 成功、1 完成）；546 步轨迹、539 张截图、2895.0 秒 H.264 MP4（129.2 MB）；视频解码、轨迹/图像/对齐与清单哈希校验 PASS |

详细结果与遗留风险见 Release 说明与包内文档。

## 进程守卫与安全边界

受保护的桌面应用以 `oai` 身份在 `desktop_guard.py` 下运行（Landlock 文件/执行/TCP 规则 + seccomp `SECCOMP_RET_TRACE` 执行中介，ptrace 监督与基于 tracee 视角 `openat2` inode 解析），按应用配置允许列表，并使用隔离的 Python 启动参数（`-I -S -B`）。

OSWorld 适配器默认处于 **strict** 模式：模型动作仅限受保护的 Python `pyautogui` 命令；bash/shell/非 Python 请求返回 HTTP 403。设置 `OSWORLD_ADAPTER_ALLOW_BASH=1` 可启用兼容模式以支持官方 bash 类 Agent，该模式明确**不是 GUI-only**。

残余边界与范围外威胁详见 `docs/SECURITY_MODEL.md`。

## 环境与可复现性

- 基础镜像：`debian:bookworm-slim@sha256:e67eeead...`，固定 Debian 快照 `20261215T000000Z`；最小 XFCE 会话（仅 xfwm4）、Xvfb、xdotool、wmctrl、scrot、Python 3.11、Pillow、DejaVu 字体。
- 任务镜像：`osw-v3-task_01:latest`（LibreOffice Calc + openpyxl）、`osw-v3-task_02:latest`（LibreOffice Writer + Mousepad）、`osw-v3-task_03:latest`（Chromium + HarborOps 应用）、`osw-v3-task_04:latest`（Chromium + ScheduleHub 应用）、`osw-v3-task_05:latest`（Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip + reportlab）。
- 验证器镜像：钉定 `python:3.12-slim` digest + 固定版本 PyPI 包（`openpyxl==3.1.5`、`pypdf==5.1.0`、`python-docx==1.1.2`）。
- 初始状态由 root 执行的 `init_state.py` 确定性生成（固定 zip 时间戳与文档元数据）。
- 预构建 arm64 镜像归档作为 GitHub Release 资产发布；源码构建使用 `harbor/build.sh`（需要访问固定 Debian 快照与验证器 pip 依赖）。
- `tools/verify_dataset.py` 校验 bundle/index/checksum/任务/OSWorld/轨迹一致性；`CHECKSUMS.sha256` 覆盖全部 7,202 个被校验载荷文件与镜像归档（元数据文档按设计排除）。

## 字段与泄漏边界

- 暴露给 Agent 的提示仅为 `harbor/tasks/<dir>/instruction.md`（与 OSWorld 任务 JSON 中的 `instruction` 完全一致）；评测时不要把其他任务文件输入模型。
- 含答案或位于验证器侧的文件不会进入 Agent 的任务容器：`tests/verify.py`、`tests/expected.json`、`tests/golden/`、`solution/solve.sh` 保留在验证器/宿主机侧；`tests/` 仅由独立验证器容器或宿主机侧指标使用。
- 每个 OSWorld 任务 JSON 的 `trajectory` 字段指向对应 `trajectories/task_0X` 目录；轨迹文件是数据/证据，不是运行时任务输入。
- 任务镜像内的 `environment/init_state.py` 与任务应用为 root 所有（`700`）；Agent 以 `oai` 身份运行。
- `INDEX.jsonl` 与 `bundle.json` 中的元数据和摘要供评测工具使用，不建议作为模型输入。

## 难度校准披露

**多模型难度校准：未运行 / 未验证。** L3/L4 为基于规则的复杂度标签。轨迹集合是单模型探索性采集，不是多模型校准的通过率结果。在完成校准实验之前，不应将其用于排行榜或多模型排名结论。校准设计见 `docs/DIFFICULTY_CALIBRATION.md`。

## 许可与第三方内容

- 任务内容、验证器、适配器、进程守卫、轨迹与文档：图虫 AI 实验室专有；公开版本仅授权非商业学术研究与评估使用（详见 `LICENSE`）。
- 第三方运行时软件（Debian 软件包、LibreOffice、Chromium、XFCE、Thunar、Mousepad、Xpdf、Ristretto、File Roller、p7zip、zip/unzip、Python 库）保留其各自许可，详见 `THIRD_PARTY_NOTICES.md`。
- 上游 OSWorld harness 为外部 Apache-2.0 软件，未内置于本仓库。

## 已知局限

- 受保护运行时仅在 `linux/arm64` 验证；原生 `x86_64` **未认证**。
- 未运行多模型难度校准；L3/L4 为基于规则的标签。
- 轨迹采集不是按任务均衡的：`task_01` 与 `task_02` 在本版本中没有官方 `reward=1.0` 成功轨迹，模型失败样本集中在 `task_01`、`task_02` 与 `task_05`。
- OSWorld 适配器 strict 模式仅支持 Python-pyautogui Agent；compat bash 模式不是 GUI-only。
- 原生上游 `run.py` 无法直接加载本公开版本的扁平目录布局，需使用 `osworld/adapter/run_task.py`。
- Oracle 参考解为程序化实现，不是逐点击 GUI 轨迹；真实 GUI rollout 单独发布在 `trajectories/`。
- PyAutoGUI `locate*` 仅支持精确模板匹配。
