# ResearchTrail · 研迹

**面向研究生的 AI 协作科研成长支持系统。**

研迹围绕研究问题，将科研记录、尝试结果、个人判断、成长证据和下一步计划连接起来，帮助研究生回答：**我在探索什么、我贡献了什么、我学到了什么、接下来准备做什么。**

这是“软件工程实践”课程的 5 人团队项目，源码见 [Brwaey/ResearchTrail](https://github.com/Brwaey/ResearchTrail)。

> 当前实现范围为 M1–M5-A，包括 AI 行动建议、周复盘辅助整理和 JSON/Markdown 业务导出。开发与验收状态见[开发进度](docs/DEVELOPMENT_PROGRESS.md)，每批实测及环境见[功能测试文档](docs/FUNCTIONAL_TESTS.md)。默认使用本地 SQLite，无需 Docker 或数据库服务器。

[打开 InnoJudge 上的 ResearchTrail](https://innojudge.ecnu.edu.cn/skill/public/18085/ResearchTrail/) · [部署、备份与重启](deploy/README.md)

[课程交付索引](docs/course.md) · [33 项用户测试表](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/user-test.html) · [模拟答辩](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/defense.html) · [讲稿与问答](docs/report.md) · [离线 PDF](汇报材料/ResearchTrail_模拟答辩.pdf)

第一次体验可从科研记录的三个示例中选一个，修改后再保存。草稿可在本地隐去疑似手机号和身份证号。模型预览会提示外发范围，采纳前仍需核对原文。共用演示账号只放虚构资料，请勿保存个人密钥。

首次上手从[本地安装与启动](#本地安装与启动)和[功能指南](docs/FEATURE_GUIDE.md)开始。接手开发可先看下表定位页面、接口与业务逻辑，再查[逐文件代码指南](docs/CODE_GUIDE.md)。

| 核心模块 | 界面入口 | 后端入口与业务逻辑 |
| --- | --- | --- |
| 账号、项目与科研记录 | [账号](frontend/src/auth.tsx)、[项目](frontend/src/projects.tsx)、[科研记录](frontend/src/records.tsx) | [账号、项目与记录 API](backend/app/api_m1.py)、[会话](backend/app/security.py)、[记录与来源版本](backend/app/records.py) |
| 研究地图、行动与复盘 | [地图](frontend/src/map.tsx)、[研究对象](frontend/src/research.tsx)、[下一步](frontend/src/planning.tsx) | [地图与规划 API](backend/app/api_m2.py)、[写入命令](backend/app/m2_commands.py)、[查询与图谱](backend/app/m2_queries.py) |
| 贡献及成长 | [我的成长](frontend/src/growth-page.tsx) | [成长 API](backend/app/api_growth.py)、[成长写入](backend/app/growth_commands.py)、[证据与版本](backend/app/growth_data.py) |
| AI 选材、执行与核对 | [模型设置](frontend/src/ai-settings.tsx)、[AI 整理](frontend/src/ai-create.tsx)、[AI 收件箱](frontend/src/ai-inbox.tsx) | [AI API](backend/app/api_ai.py)、[任务与采纳](backend/app/ai_commands.py)、[模型调用与队列](backend/app/ai_worker.py) |
| 数据导出 | [数据导出页](frontend/src/export-page.tsx) | [预览与下载 API](backend/app/api_exports.py)、[导出范围和格式](backend/app/export_data.py) |

前端由 [React/Vite 入口](frontend/src/main.tsx)挂载，经过[路由与会话壳层](frontend/src/shell.tsx)和[请求封装](frontend/src/api.ts)访问 FastAPI 的 `/api/v1`。后端由 [run.py](backend/run.py)启动，在[应用工厂](backend/app/main.py)组装路由与服务，并通过[数据库层](backend/app/db.py)管理 SQLite 连接和 Alembic 迁移。AI 任务固定用户选中的材料，模型结果经结构与引用校验后进入收件箱，由用户确认后才写入正式业务对象。

## 文档入口

| 文档 | 内容 |
| --- | --- |
| [课堂技术架构](docs/software/architecture.md) | **课堂技术展示入口**：系统结构、六层实际技术选型、AI 数据流与人工确认边界 |
| [原型设计与页面图](docs/software/prototype/) | 六张实际开发页面图；本地打开 `docs/software/prototype/index.html`，讲稿位于 `汇报材料/` |
| [功能全景与操作指南](docs/FEATURE_GUIDE.md) | **组员上手先读**：按实际页面讲解全部功能、操作与限制，附完整体验路线和对应测试用例 |
| [代码与模块指南](docs/CODE_GUIDE.md) | 核心模块调用路径，以及前后端源码、配置、迁移、运维脚本与测试逐文件索引 |
| [问题定义与产品描述](docs/requirements/problem_definition.md) | 5W1H 问题定义、目标用户、产品能力、使用边界与验证假设 |
| [软件系统功能规格说明书](docs/requirements/functional_specification.md) | 系统角色、细化功能树、AI 工作流、领域模型与验收追溯 |
| [文献阅读报告（正式版）](docs/algorithm/research.md) | 基于本地 PDF 精读三篇文献，分析方法、算法、实验与局限，并结合实际代码讨论设计和评价；[课堂讲稿](docs/algorithm/research-presentation.md)单独控制在 10–15 分钟 |
| [项目说明](docs/PROJECT_OVERVIEW.md) | 产品定位、全部功能规格、当前与后续范围、课程交付 |
| [全局架构与数据流](docs/ARCHITECTURE.md) | 模块边界、对象关系、API、归属、事务、版本和未来模块约定 |
| [开发进度记录](docs/DEVELOPMENT_PROGRESS.md) | 里程碑、任务、实际验证结果、决策变化与待办 |
| [功能测试文档](docs/FUNCTIONAL_TESTS.md) | 分模块测试步骤、预期结果、边界与异常、后续预留用例、执行与缺陷记录 |
| [沟通管理计划](docs/mgmt/communication_mgmt_plan.md) | 按生命周期明确沟通内容、频度、方式、产出物，以及职责、响应与记录规则 |
| [风险管理计划](docs/mgmt/risk_mgmt_plan.md) | 风险维度与影响分级、优先权、跟踪频率、触发条件、应对措施及责任角色 |

组员推荐阅读顺序：**本页安装说明 → 问题定义与产品描述 → 功能指南理解和体验 → 功能测试文档逐项验证**。准备测试时使用测试文档的独立环境和虚构材料。指南随功能变更同步维护，操作说明不代表已通过验收。

## 当前可以做什么

- 注册、登录、退出；同一后端的不同账号拥有独立的项目和记录。
- 创建、修改、归档和恢复研究项目；未建项目也可以保存随手记。
- 新建随手记、论文阅读、实验尝试、AI 协作或灵感疑问，编辑背景、行动、观察、判断和后续想法。
- 导入 `.md` / `.txt`，预览后保存；支持 UTF-8/BOM，单文件最大 1 MiB。
- 查看与修订原始材料、添加参考链接、回看记录历史与来源版本。
- 按中文关键词、项目、类型、工作状态和结果判断筛选，分页浏览，删除与恢复记录。
- 保存失败保留输入；会话过期可原地重新登录；并发编辑提示冲突。
- 刷新或重启后继续使用；通过命令备份数据库。

- 手动建立研究问题、发现和候选方向，把已有记录主动关联到地图；支持跨项目脉络、缩放、局部展开、布局保存和窄屏列表。
- 管理方向优先级与状态，创建行动，以一句结果说明结项，也可同时新建结果记录并关联方向。
- 保存尝试复盘和手动周复盘，固定当时材料版本；来源变化提示复核，删除与恢复保留历史。

- 通过“模型设置”填写 URL、模型名和 API Key，生成探索卡草稿或地图关系建议；在 AI 收件箱核对、修改、采纳或拒绝。

- 在“我的成长”记录贡献、管理能力标签与实例、保存理解前后对照；可先保存自述，再补固定版本依据。
- 从记录、行动、复盘进入成长表单，从成长显式创建后续行动；周复盘可选择贡献与成长版本。
- 选择记录生成 AI 贡献候选，核对本人、AI 和他人的参与后逐条采纳。
- 选择记录、研究对象、行动、复盘、贡献与成长的具体字段，获取行动建议并逐条采纳。
- 先手写保存周复盘，再让 AI 辅助整理，逐字段追加或替换；通过账号区导出业务 JSON 或记录/复盘 Markdown。

四个主导航均已开放。AI 仅在用户选择材料并发起任务后调用其配置的模型；不抓取链接，不提供团队共享、云端同步、PDF 解析、密码找回、历史回滚或永久删除。

## 本地安装与启动

准备 **Git、Python 3.12、Node.js 24 和 npm**。已有项目目录时直接在该目录安装依赖，可跳过克隆。

### Windows（PowerShell）

```powershell
git clone https://github.com/Brwaey/ResearchTrail.git
Set-Location ResearchTrail
py -3.12 -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd --prefix frontend ci
```

如果没有 `py` 启动器，可先用 `python --version` 确认解释器为 3.12，再用 `python -m venv backend/.venv`。

打开两个 PowerShell 窗口，在仓库根目录分别启动后端和前端。

```powershell
# 第一个窗口
.\backend\.venv\Scripts\python.exe backend/run.py
# 第二个窗口
npm.cmd --prefix frontend run dev -- --strictPort
```

### macOS / Linux

```bash
git clone https://github.com/Brwaey/ResearchTrail.git
cd ResearchTrail
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
```

如果本机 `python3` 已是 3.12，可用它代替 `python3.12`。

在第一个终端启动后端：

```bash
backend/.venv/bin/python backend/run.py
```

在第二个终端启动前端：

```bash
npm --prefix frontend run dev -- --strictPort
```

### 打开应用

打开 **<http://127.0.0.1:5173>**，创建自己的账号。后端默认位于 `127.0.0.1:8000`。首次启动会自动创建目录和 SQLite 数据库、执行 Alembic 迁移；后续启动保留数据并应用新迁移。迁移失败会停止启动并报告原因。

- [API 文档](http://127.0.0.1:8000/docs)
- [存活检查](http://127.0.0.1:8000/api/v1/health/live)
- [数据库及迁移就绪检查](http://127.0.0.1:8000/api/v1/health/ready)

不需要手动建表。后端为单个服务进程；数据库忙时最多等待 5 秒，超时提示重试。用 `Ctrl+C` 停止服务。

### 可选配置

默认配置可以直接启动。需要修改时，将 `.env.example` 复制为仓库根目录的 `.env`：

| 变量 | 默认值 / 用途 |
| --- | --- |
| `EDUTOY_DB_PATH` | `data/edutoy.sqlite3`；可用绝对路径，相对路径始终从仓库根目录解析 |
| `EDUTOY_HOST` / `EDUTOY_PORT` | `127.0.0.1` / `8000`，后端监听地址 |
| `EDUTOY_ORIGINS` | 本地 5173 / 4173 的 localhost 与 127.0.0.1 来源，逗号分隔 |
| `EDUTOY_AI_KEY_PATH` | `data/ai-master.key`，模型 Key 的本地主密钥文件，首次配置模型时自动生成 |
| `EDUTOY_SECURE_COOKIE` | `false`；HTTPS 部署时设置为 `true` |
| `EDUTOY_LOG_LEVEL` | 默认 `INFO`，可选 `DEBUG`、`INFO`、`WARNING`、`ERROR`、`CRITICAL` |
| `EDUTOY_LOG_PATH` | 默认 `data/logs/yanji.log`，相对路径从仓库根目录解析。在 `.env` 中设置 `EDUTOY_LOG_PATH=` 可仅输出到终端。 |

前端 `/api` 请求由 Vite 代理到后端。若修改后端端口，启动 Vite 时同时指定目标，例如：

```bash
EDUTOY_API_TARGET=http://127.0.0.1:8002 npm --prefix frontend run dev -- --strictPort
```

PowerShell 对应写法如下。

```powershell
$env:EDUTOY_API_TARGET = 'http://127.0.0.1:8002'
npm.cmd --prefix frontend run dev -- --strictPort
```

修改前端地址或端口时也要更新后端 `EDUTOY_ORIGINS`。以上命令用于本机开发。HTTPS 子路径托管见[部署说明](deploy/README.md)。

### 查看运行日志

通过 `backend/run.py` 启动时，应用事件默认按 JSON Lines 写到终端标准错误和 `data/logs/yanji.log`。单个日志文件达到 5 MiB 时轮换，最多保留 3 个备份。启动入口关闭 Uvicorn 的默认访问日志，应用会记录启停、HTTP 请求、AI 任务状态及重启恢复摘要。

排查一次请求时，在浏览器网络面板或错误响应中找到请求 ID。用响应头 `X-Request-ID` 的值在日志中找到对应的 `http_request` 行。可核对请求方法、路由模板、状态码、用时与错误码。日志只保留诊断所需的元数据，不包含密钥、提交内容、原始网址或异常原文。

## 数据位置与备份恢复

默认数据文件为 **`data/edutoy.sqlite3`**，包含账号、会话、项目、记录、来源、研究关系、行动、复盘、布局及历史。每台电脑独立运行时拥有自己的文件；GitHub 只同步代码和文档。数据库、备份、环境文件和密钥均被 Git 忽略。

创建一致性备份（可在服务运行时使用；目标文件必须尚不存在）：

```bash
backend/.venv/bin/python backend/scripts/backup.py backups/yanji-2026-10-02.sqlite3
```

PowerShell 中可用 `.\backend\.venv\Scripts\python.exe backend/scripts/backup.py backups/yanji-2026-10-02.sqlite3`。

恢复步骤：

1. 停止后端，确认没有其他进程访问当前数据库。
2. 先用上述命令备份当前数据库到另一个新文件。
3. 将待恢复备份复制到 `EDUTOY_DB_PATH` 指向的位置，默认示例：`cp backups/yanji-2026-10-02.sqlite3 data/edutoy.sqlite3`。
4. 按原命令启动后端，检查就绪接口及账号内记录。

备份包含完整的私有材料和账号数据，请保存在合适的位置。本轮仅使用 SQLite 默认 DELETE 日志模式。

## M2 使用与升级

已有 M1 数据时，先停止旧后端，创建一次升级前备份：

```bash
backend/.venv/bin/python backend/scripts/backup.py backups/before-upgrade-2026-10-03.sqlite3
backend/.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
backend/.venv/bin/python backend/run.py
```

备份目标已存在时请更换文件名。首次安装不需要备份不存在的库。当前代码会从 `0001_m1` 依次执行 `0002_m2`、`0003_m3`、`0004_m4`、`0005_m5a`，保留原账号、记录、来源及历史；前端仍在另一终端启动。若升级失败，保留错误信息与原库，停止服务后按备份恢复步骤处理。

演示入口：[科研记录](http://127.0.0.1:5173/records) · [研究地图](http://127.0.0.1:5173/map) · [下一步](http://127.0.0.1:5173/next)。

1. 在项目 A 创建研究问题，从一条未达预期的实验记录点击“建立地图关联”。
2. 在地图记录暂定发现，填写适用条件，添加原文片段及固定版本证据。
3. 从发现提出项目 B 的方向，保存“源于”关系；切换项目 A 查看跨项目节点。
4. 从方向创建行动，结项填写结果说明；可同时新建记录，并明确勾选关联方向。
5. 从记录或行动开始尝试复盘；在“下一步 → 复盘”选择本周材料，保存自己的判断。
6. 保存后通过“据此创建行动”继续探索；修订来源后回到发现或关系详情核对旧依据。

记录只有建立有效关系后才进入地图。画布最多显示 150 节点，超出会提示截取；“浏览全部对象”提供完整分页。拖动或自动整理后点击“保存布局”，各项目与总览分别保存位置。窄屏默认列表，所有关联均可通过表单完成。结项不会自动关闭方向、改变记录结果或生成 AI 结论。

## M3 使用流程：你的模型 API 与 AI 收件箱

1. 打开账号区的 [模型设置](http://127.0.0.1:5173/settings/model)，填写 API URL、模型名和 API Key，点击“保存配置”或“保存并测试”。支持 OpenAI Chat Completions 兼容接口；基础 URL 后追加 `/chat/completions`，完整地址不重复追加，不自动添加 `/v1`。页面显示最终请求地址。
2. 云端使用 HTTPS，本机模型可用 HTTP 的 `localhost`、`127.0.0.1` 或 `[::1]`。模型名原样传递，不需要固定供应商或代码配置；不跟随重定向。更换地址必须重新输入 Key。
3. 在已保存记录详情点击“AI 整理”，勾选正文、字段或来源；可指定片段范围（Unicode 字符索引，起点包含、终点不包含）。预览只发送所选材料，每次最多 32,000 字符。
4. 创建任务后可离开页面或继续手动记录。进入 [AI 收件箱](http://127.0.0.1:5173/records/ai) 对照当前内容与草稿：空字段默认勾选，已有内容需手动勾选替换。缺失信息不会要求模型补造；原始正文与来源不会被覆盖。
5. 从地图“AI 建议关联”选择 2–20 个已有对象，至少一条科研记录。一次最多 10 条建议；逐条核对方向、理由与原文引用后采纳，也可修改或拒绝。候选不进入正式地图，已有关系不会重复创建。
6. 来源更新后必须核对旧依据仍适用，或重新选择最新材料生成；来源已删除或项目归档时阻止采纳。正式修改历史可返回对应建议及依据。

收件箱支持状态/类型/项目筛选、分页、任务取消、显式重试与批量拒绝。模型鉴权失败不会退出研迹账号；生成失败不改变科研记录。连接测试只发送固定短文本；测试通过不保证所有科研输出都符合结构与引用要求。

### 密钥、升级与恢复

API Key 只在后端以 Fernet 密文保存。主密钥默认在 `data/ai-master.key`，POSIX 权限为 `0600`；设置页只显示已配置，不返回明文。Key 和数据均不提交 Git。

M3 历史版本通过 `0003_m3` 加入模型功能；当前启动将继续升级到 `0005_m5a`。升级前先备份 SQLite、安装锁定依赖；M4/M5-A 迁移功能验收安排在集中测试。旧库不会生成演示记录，也不会发起模型请求。

跨电脑恢复时，数据库备份与主密钥需分别恢复到配置的位置。**现有 SQLite 备份命令不包含主密钥**；请单独保管该文件。已有密文而主密钥缺失/不匹配时，应用不会自动覆盖它，AI 功能提示恢复主密钥，手动记录照常可用。配置页的清除操作只清除当前 Key，不会撤销旧备份中的密文。

### 常见问题

| 反馈 | 处理方式 |
| --- | --- |
| 地址或模型不存在 | 核对页面展示的最终 URL 和模型名；接口必须兼容 Chat Completions |
| 鉴权失败 / 访问被拒绝 | 检查 Key 与模型权限；无需重新登录研迹 |
| 限流、超时、连接失败 | 检查服务与网络，必要时缩小材料范围后手动重试；默认总时限 120 秒 |
| 输出结构或引用错误 | 模型返回的草稿未入库，调整材料或模型后重试；应用不会自动追加付费修复调用 |
| AI 护栏拦截 | 到 AI 收件箱查看任务详情。若任务说明要求改变系统规则，或选材包含当前模型密钥，调整说明或材料后重新发起。若返回了工具调用，更换模型或调整材料后重试。见[护栏与任务错误](docs/FEATURE_GUIDE.md#护栏与任务错误) |
| 来源已变化 / 版本冲突 | 重新载入当前版本，保留编辑内容并核对，或重新生成 |
| 主密钥缺失 | 恢复原 `ai-master.key`，不要用新文件替代旧主密钥 |

外部请求由后端发送，不受浏览器跨域限制。全局最多运行 2 个任务，每账号 1 个运行、5 个排队；断电/重启中断的运行任务标记失败，需手动重试，排队任务重新校验后继续。取消会尽力中止本地请求，但不能保证上游撤销已发生的处理或计费。

本轮不提供多模型配置列表、流式对话、网页抓取、原生 Anthropic/Gemini 协议、AI 创建研究节点、自动规划或成长评分。模拟模型仅供测试，不进入正式产品流程。真实供应商可用性和输出质量需在用户配置后验收。

## M4 贡献与成长使用流程

当前状态为“实现完成，待集中验证”。先完成独立测试库验证，再升级日常库；本次交付没有启动或迁移日常数据库。

1. 从科研记录详情点击“记录我的贡献”，或到“我的成长 → 贡献时间线”新建。填写发生日期与本人参与，分别说明 AI/他人帮助，并勾选本人确认。无材料时标为“用户自述／待补依据”。
2. 在“能力档案”点击添加标签建议或自定义标签，再创建实例。选择完成方式和依据类型；“材料记录”须有记录/行动/复盘，“任务实践”须引用有结果说明的完成行动快照。
3. 在“理解变化”分别填写之前与现在的理解，按需添加之前/触发/现在依据。研究问题可不选；不会自动修改问题结论。
4. 在成长详情查看依据和历史。来源变化提示复核，固定版本保留；可打开来源当前内容对照，然后明确确认旧依据仍适用。来源删除显示占位，恢复来源后重新检查。
5. 点击“据此创建行动”，核对预填项目和下一步内容再保存。行动与发起它的成长版本一起保存；周复盘可选择当时贡献与成长版本。
6. 在成长页点击“AI 寻找贡献候选”，选择 1–20 条记录的字段/来源并预览。使用已有模型配置，最多返回 10 条候选；本人参与未知时留空。采纳前核对日期、项目、依据及本人参与；至少保留一项原引用。用户增补内容会单独标记。

发生日期是本地日历日期；周复盘仍按 UTC 区间内的版本变化筛选，因此补记去年经历也可能成为本周新增材料。标签显示实例数量和最近经历，不计算能力等级、分数或贡献比例。

M4 新增 `0004_m4`；M1–M3 迁移不变。升级流程仍为：停止后端 → 备份 SQLite（主密钥另存）→ 更新依赖 → 启动后端自动迁移。升级失败停止启动并保留原库。M5-A 另以 `0005_m5a` 加入行动建议、周复盘辅助与业务导出；AI 自动理解变化、自动日程安排及自动周总结不在当前范围。

## AI 行动、周复盘与业务导出（M5-A）

1. 在“下一步 → 行动”点击“AI 建议行动”，也可从记录、问题、方向、成长或已保存复盘进入。入口只预选对象；勾选具体字段、填写目标与可选限制后预览，确认才发送。
2. 每次 1–20 个对象，包含目标与限制的总文字上限 32,000 Unicode 字符；不自动展开下层依据。贡献/成长保留用户自述标识。一次最多 5 条候选，逐条修改并采纳后创建待开始行动；预计日期由用户决定，不自动改变方向或结果。
3. 已保存的周期复盘详情提供“AI 辅助整理”。先留下自己的本周推进、认识变化、受阻事项或下一步选择，再选择参考材料。参考材料只能来自该复盘已关联的固定版本，需要添加时先编辑复盘。历史版本与选择时的当前版本分别记录。
4. 收件箱新增行动建议、周复盘整理类型。周复盘每字段可不采用、追加或替换，追加前展示完整结果；已有文字默认不采用。采纳时重查版本，原草稿与采纳历史保留，业务详情显示当次依据。部分字段采纳即结束该条建议。
5. 账号区“数据导出”先选格式再选范围：全部、选定项目、未归类或手选对象。JSON 覆盖正式业务类型，Markdown 只选择记录与复盘；详情有快捷入口。
6. 先预览数量、固定版本、跨项目依据、归档内容与删除占位，再下载。预览后内容变化返回冲突，需要重新预览。空范围、超过 5,000 条对象/版本/关联摘要或 20 MiB 时要求缩小范围，不截断。

JSON `format_version` 为 `yanji.business.v1`，包含 `exported_at`、`selection`、`objects`、`fixed_versions`、`source_versions`、`graph_nodes`、`links`。只收录当前内容和实际引用的旧版本，普通范围外链接只有摘要；不导出完整历史、画布位置、账号/模型凭据、完整 AI 任务、模型原始响应或未采纳建议。Markdown 为 UTF-8 单文件，包含目录与固定依据附录；用户文字按安全文本呈现，原有 Markdown 控制字符会转义，外部来源链接只开放 HTTP/HTTPS。导出文件暂不支持重新导入。

分享前请核对范围，系统不会自动改写正文来脱敏。业务导出不替代 SQLite 备份；恢复完整应用仍使用数据库备份，恢复模型配置需另行保存主密钥。M5-A 未增加运行服务，实际升级前按前文停服备份，本轮未迁移日常库。

## 开发检查

完整功能用例、隔离测试环境、真实模型人工核对和执行记录见[功能测试文档](docs/FUNCTIONAL_TESTS.md)。下列命令用于本地检查。各批次的验证范围以实际执行记录为准。

[GitHub Actions CI](.github/workflows/ci.yml) 在推送到 `main`、向 `main` 发起或更新拉取请求时运行，也可手动触发。后端检查锁定依赖、Ruff 检查与格式，并运行 pytest。前端用锁定依赖执行类型检查和生产构建，再用 Playwright/Chromium 测试桌面和手机尺寸。浏览器测试使用本机模拟模型、独立 SQLite 数据库和测试主密钥。

后端（在 `backend/` 内执行）：

```bash
.venv/bin/python -m pytest -q
.venv/bin/ruff check app scripts tests migrations run.py
.venv/bin/ruff format --check app scripts tests migrations run.py
# 仅静态比较 M5-A 迁移源码和模型，不打开数据库
.venv/bin/python scripts/check_m5_schema.py
```

前端（在 `frontend/` 内执行）。以下构建用于独立开发目录。线上主机请按[部署手册](docs/software/deployment.md)在临时目录构建，避免覆盖服务中的静态资源。课程结构和题号核验另见[工程检查](docs/software/code_quality.md)。

```bash
npm run generate:api
npm run typecheck
npm run format:check
npm run build
npx playwright install chromium
npm run test:e2e
```

后端测试使用临时 SQLite 文件，经过与应用相同的迁移和连接配置。Playwright 自动启动测试专用后端 `8001`、前端 `5174` 和模拟模型 HTTP 服务 `8099`，每轮新建临时数据库与主密钥，覆盖桌面和手机尺寸；不读取或重置日常数据。请确保测试端口空闲。

API 以 FastAPI OpenAPI 为准。修改接口后运行 `generate:api`，同步 `backend/openapi.json` 与 `frontend/src/api.generated.ts`。Python 依赖约束位于 `requirements.in`，锁定安装结果位于 `requirements.txt`；npm 使用 `package-lock.json`。

Windows 可在 `backend/` 内使用 `.\.venv\Scripts\python.exe -m pytest -q` 和 `.\.venv\Scripts\ruff.exe` 执行检查，前端命令使用 `npm.cmd`。现有 `generate:api` 使用 POSIX 虚拟环境路径。在 PowerShell 的 `frontend/` 目录可按相同步骤更新契约。

```powershell
..\backend\.venv\Scripts\python.exe ..\backend\scripts\export_openapi.py
npx.cmd --no-install openapi-typescript ../backend/openapi.json -o src/api.generated.ts
npx.cmd --no-install prettier --write src/api.generated.ts
```

修改数据模型后，从仓库根目录生成迁移，并审查生成的批处理和数据保留逻辑：

```bash
backend/.venv/bin/alembic -c backend/alembic.ini revision --autogenerate -m "describe_change"
```

提交迁移文件，并在临时数据库上验证全新升级和旧版本升级。就绪接口自动比较 Alembic head，无需手动修改版本常量。当前模型与迁移是否一致可用 `backend/.venv/bin/alembic -c backend/alembic.ini check` 检查。

## 仓库结构

```text
ResearchTrail/
├── README.md
├── .env.example
├── .github/workflows/ci.yml # 自动执行后端检查和前端浏览器测试
├── docs/                    # 课程索引、需求、设计、测试与复盘
├── code/                    # 课堂构建、验证、示例和本地识别规则
├── tests/                   # 规则单测、课堂页面集成测试、用户测试表
├── deploy/                  # systemd 服务与前端发布
├── 汇报材料/                # 答辩 PDF 与历史材料
├── backend/
│   ├── app/                 # API、认证、模型、事务服务与配置
│   ├── migrations/          # Alembic 表结构版本
│   ├── scripts/             # 备份与 OpenAPI 导出
│   ├── tests/               # 数据库/API 集成测试
│   ├── openapi.json
│   ├── requirements.txt
│   └── run.py               # 迁移并启动服务
├── frontend/
│   ├── src/                 # 中文页面、查询缓存与 API 类型
│   ├── e2e/                 # Playwright 关键流程测试
│   └── package.json
└── data/                    # 首次运行生成，不进入 Git
```

[逐文件代码指南](docs/CODE_GUIDE.md)列出源文件、生成文件、配置、迁移与测试的职责和维护入口。

## 后续目标与协作

产品以自我调节学习中的目标设定、执行监控、反思和调整为设计主线。改善掌控感是预期价值，实际效果尚未验证。下一步按 **M5-B 集中验证（M1–M5-A 回归、旧库升级和真实接口）→ 缺陷修复、运行说明与课程演示**推进，完整规格保留在项目说明中。

- 开发前查看产品说明、架构与进度，按功能编号拆分任务。
- 功能变更同步数据流、API、测试与文档；经过实际验证后才标记完成。
- 每次功能开发或修复同步更新[功能测试文档](docs/FUNCTIONAL_TESTS.md)的用例、预期、实际入口和覆盖映射；暂未执行的测试保留“未执行”，后续运行时追加批次结果。开发约定见 [AGENTS.md](AGENTS.md)。
- 原始材料、用户判断和 AI 建议分别保存，AI 建议经用户确认后才能写入正式对象。
- 公开演示使用虚构或脱敏材料；真实科研数据和 API 密钥不进入仓库。

课程参考：[课程仓库](https://github.com/bettermorn/IntelligentSWEPractice) · [课程 Wiki](https://github.com/bettermorn/IntelligentSWEPractice/wiki)。产品方案属于本团队设计，课程要求以教师发布材料为准。
