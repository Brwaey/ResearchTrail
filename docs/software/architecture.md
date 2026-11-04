# 研迹软件技术架构

更新日期：2026-11-04 · 对应 M1–M5-A 已实现代码

[返回项目](../../README.md) · [原型页面图](../../汇报材料/原型页面图.md) · [完整数据与接口约定](../ARCHITECTURE.md) · [开发与验证记录](../DEVELOPMENT_PROGRESS.md)

研迹面向使用生成式 AI 辅助科研的研究生，将科研记录、研究关系、个人成长与后续行动连接起来。系统采用 **React 前端 + FastAPI 后端 + SQLite 本地文件**，模型能力通过用户配置的兼容 API 接入。

本文是课堂技术方案入口。前四节说明系统结构、每层选型和关键数据流；详细字段、API 与历次迁移约定以 [全局架构文档](../ARCHITECTURE.md) 为准。功能已实现与验收通过分别记录。

## 1. 系统结构

```mermaid
flowchart TB
    U[研究生用户] --> UI[前端交互层：React / TypeScript / Vite]
    UI -->|同源 /api/v1| API[API 层：FastAPI / Pydantic / OpenAPI]
    API --> S[业务服务：记录 / 图谱 / 成长 / 行动与复盘 / 导出]
    API -->|选材与任务请求| W[流程编排：Python asyncio / 任务状态机]
    W -->|httpx / Chat Completions| LLM[用户配置的模型 API]
    LLM -->|生成文本| W
    W --> C[结构与引用校验 / 保存候选]
    C --> UI
    UI -->|用户修改、采纳或拒绝| API
    API -->|采纳时检查归属与版本| S
    S --> DB[(SQLite：正式数据 / 固定版本 / 引用)]
    W --> Q[(同一 SQLite 文件：任务 / 配置密文)]
    C --> Q
```

运行与安全能力贯穿各层：单进程 Uvicorn、Cookie 会话、Origin/CSRF 校验、密码哈希、模型密钥加密、健康检查和备份。图中两处存储是**同一个 SQLite 文件中的不同数据职责**。

## 2. 每一层的技术选型

| 层级 | 实际技术 | 主要职责与选择原因 |
| --- | --- | --- |
| 前端交互层 | React 19、TypeScript、Vite；React Router、TanStack Query；React Flow、Dagre | 四个主页面共用组件与请求缓存；React Flow 支持地图交互，Dagre 负责自动布局；地图和成长等模块按路由加载 |
| API 层 | Python 3.12、FastAPI、Pydantic、OpenAPI；openapi-typescript | 校验参数、认证与归属，统一错误格式；由后端契约生成前端类型，降低两端接口不一致的风险 |
| Agent／流程编排层 | Python asyncio、自建任务状态机、SQLite 持久任务队列 | 针对五类确定流程分派提示词、材料、校验和采纳；当前使用受控 AI 工作流，无自主工具调用循环，也未引入 LangChain 或 LangGraph |
| 模型层 | httpx.AsyncClient；OpenAI 兼容 Chat Completions | 用户填写 API URL、模型名和 Key；后端发起非流式请求，处理超时、取消与失败；兼容协议与具体供应商分开 |
| 数据层 | SQLite、Python sqlite3、SQLAlchemy 2、Alembic | 保存业务对象、不可变修订、固定引用和任务；本地文件便于小规模运行与备份；研究图谱用关系表表达，不另设图数据库 |
| 基础设施与安全层 | Vite + 单进程 Uvicorn；Argon2、HttpOnly Cookie、Origin/CSRF、Fernet；sqlite3.backup | 两个本地服务即可启动；保护账号与模型凭据，提供健康检查和一致性备份；当前无需 Docker、Redis 或独立数据库服务 |

**选型取舍：** 当前优先支持五人团队开发与研究生个人使用。材料由用户明确选择，因此没有向量库或自动 RAG 检索；固定流程由进程内执行器管理，因此没有独立任务服务器。后续若需要公网部署、大规模并发或语义检索，再根据需求调整，不能把这些能力当作已经实现。

## 3. AI 数据流与人工确认

五类 AI 功能：**探索卡整理、已有对象关系建议、贡献候选、行动建议、手写周复盘辅助整理**。它们共用同一套模型配置、任务执行器和待确认收件箱。

```mermaid
sequenceDiagram
    actor U as 用户
    participant F as 前端
    participant A as FastAPI / 业务服务
    participant D as SQLite
    participant W as 进程内执行器
    participant M as 模型 API
    U->>F: 选择字段与材料，预览发送范围
    F->>A: 提交对象版本与请求 UUID
    A->>D: 短事务保存固定输入和 queued 任务
    A-->>F: 返回任务 ID
    W->>D: 校验配置与输入，标记 running 并提交
    W->>M: 发送选定材料（期间不持有数据库事务）
    M-->>W: 返回文本
    W->>W: 校验 JSON、业务结构和原文引用
    W->>D: 保存候选或失败信息
    F->>A: 查询任务与候选
    A-->>F: 候选、固定依据、当前版本状态
    U->>F: 核对、修改并选择采纳
    F->>A: 建议版本、目标版本、最终采纳内容
    A->>D: 同一事务保存正式内容、修订和采纳结果
    A-->>F: 正式对象与处理结果
```

- **生成与采纳分离：** 模型输出只能成为候选，不能直接改写研究结论。原文能定位不等于它一定支持候选，仍需用户判断。
- **任务状态：** `queued → running → succeeded / failed / cancelled`。全局最多同时运行 2 个任务，每账号 1 个运行、最多 5 个排队。前端轮询状态。
- **失败与重启：** 生成失败不覆盖手动内容；中断的运行任务标为失败，不自动重复发送。排队任务重启后重新校验。显式重试创建新任务。
- **边界：** 材料默认最多 32,000 个 Unicode 字符；模型请求总时限默认 120 秒，响应体最多 1 MiB。不自动补发模型修复请求，也不抓取材料中的外部链接。

## 4. 数据一致性与个人数据边界

| 需要解决的问题 | 实现方式 |
| --- | --- |
| 整理后还能看到当时原文吗？ | 原始材料、用户正文、AI 候选分别保存；历史只追加，引用固定记录修订与来源版本 |
| 两处编辑会覆盖吗？ | 写入携带 `expected_version`，过期版本返回冲突；前端保留输入，用户核对后重试 |
| 网络重试会重复创建吗？ | 创建命令使用请求 UUID，采纳按建议标识去重；正式对象、历史和采纳结果同事务提交 |
| 证据后来变化或删除怎么办？ | 保留旧引用，变化后提示复核；删除后显示不可用占位，阻止将其作为新采纳依据 |
| 不同账号能互相看到吗？ | 后端从会话确定所有者，查询与变更检查归属；每台电脑独立运行时使用自己的数据库文件 |
| Key 与数据库如何保护？ | 密码用 Argon2 哈希；API Key 用 Fernet 加密，主密钥单独保存；数据库、备份和密钥不提交 Git |

默认数据库为 `data/edutoy.sqlite3`。启动时自动执行 Alembic 迁移到当前 head `0005_m5a`；每个连接启用外键和 5 秒锁等待。SQLite 适用于当前单后端进程与短事务，不能据此宣称已具备大规模并发服务能力。

## 5. 代码与运行入口

| 架构内容 | 对应实现 |
| --- | --- |
| 前端页面、路由与依赖 | [frontend/src](../../frontend/src)、[package.json](../../frontend/package.json)、[Vite API 代理](../../frontend/vite.config.ts) |
| API 与身份边界 | [main.py](../../backend/app/main.py)、[security.py](../../backend/app/security.py)、[api_*.py 所在目录](../../backend/app) |
| AI 材料、提示词与任务 | [ai_materials.py](../../backend/app/ai_materials.py)、[ai_prompts.py](../../backend/app/ai_prompts.py)、[ai_worker.py](../../backend/app/ai_worker.py) |
| AI 采纳与规划 | [ai_commands.py](../../backend/app/ai_commands.py)、[ai_planning.py](../../backend/app/ai_planning.py) |
| 记录、图谱与成长 | [records.py](../../backend/app/records.py)、[m2_commands.py](../../backend/app/m2_commands.py)、[growth_commands.py](../../backend/app/growth_commands.py) |
| 数据、迁移与凭据 | [db.py](../../backend/app/db.py)、[migrations/versions](../../backend/migrations/versions)、[ai_credentials.py](../../backend/app/ai_credentials.py) |
| 导出与备份 | [export_data.py](../../backend/app/export_data.py)、[backup.py](../../backend/scripts/backup.py) |

安装方式见 [README](../../README.md#本地安装与启动)。安装依赖后，在仓库根目录分别启动两个终端：

```bash
# 终端 A：启动后端，先自动迁移，再提供 API
backend/.venv/bin/python backend/run.py

# 终端 B：启动前端，由 Vite 代理 API
npm --prefix frontend run dev -- --strictPort
```

默认前端为 `http://127.0.0.1:5173`，后端为 `http://127.0.0.1:8000`。`/api/v1/health/live` 检查进程，`/api/v1/health/ready` 检查数据库与迁移 head。备份和测试使用独立数据文件，具体步骤见 README 与功能测试文档。

## 6. 实现与验证状态

主要功能代码已齐备，课堂页面图来自实际开发界面，使用虚构科研材料；展示截图本身不是完整功能验收。

仓库记录的 **2026-10-05 Windows 回归为后端 86 项、浏览器 26 项通过**，是历史结果。本次只整理汇报材料与文档，没有重新运行功能测试或调用真实模型。真实模型质量、手工与可用性验证仍待完成；原记录中的全仓 Prettier 格式问题也不据此关闭。详见 [开发进度](../DEVELOPMENT_PROGRESS.md) 和 [测试批次](../FUNCTIONAL_TESTS.md)。
