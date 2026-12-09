# ResearchTrail 代码与模块指南

[项目入口](../README.md) · [功能操作指南](FEATURE_GUIDE.md) · [全局架构与数据流](ARCHITECTURE.md) · [功能测试](FUNCTIONAL_TESTS.md)

本指南用于从页面功能定位接口、业务规则、持久化和测试入口。适用范围是仓库中实际运行的代码、配置、生成契约与测试。课程汇报素材和界面原型另见[展示入口](software/prototype/README.md)。

## 从界面追踪到数据库

| 想理解的流程 | 建议阅读顺序 |
| --- | --- |
| 后端怎样启动 | [run.py](../backend/run.py) 创建设置并启动服务 → [main.py](../backend/app/main.py) 装配应用 → [db.py](../backend/app/db.py) 初始化连接并迁移 → 健康接口核对数据库版本。 |
| 接口怎样被调用 | [main.tsx](../frontend/src/main.tsx) 挂载界面 → [shell.tsx](../frontend/src/shell.tsx) 管理会话与路由 → [api.ts](../frontend/src/api.ts) 发送同源请求 → [Vite](../frontend/vite.config.ts) 转发给 FastAPI。 |
| 一条科研记录怎样保存 | [records.tsx](../frontend/src/records.tsx) 提交 → [api_m1.py](../backend/app/api_m1.py) 校验请求与归属 → [records.py](../backend/app/records.py) 保存记录、来源与快照 → [test_records.py](../backend/tests/test_records.py) 覆盖版本冲突和隔离。 |
| 怎样将研究材料变成行动 | [map.tsx](../frontend/src/map.tsx) 和 [planning.tsx](../frontend/src/planning.tsx) 发起操作 → [api_m2.py](../backend/app/api_m2.py) 路由 → [m2_commands.py](../backend/app/m2_commands.py) 校验并保存 → [m2_queries.py](../backend/app/m2_queries.py) 输出重新查询的图或列表。 |
| 成长证据怎样保留 | [growth-editor.tsx](../frontend/src/growth-editor.tsx) 编辑 → [api_growth.py](../backend/app/api_growth.py) 路由 → [growth_commands.py](../backend/app/growth_commands.py) 保存并绑定固定版本 → [growth-data](../backend/app/growth_data.py) 整理对外展示。 |
| 如何导出选定内容 | [export-page.tsx](../frontend/src/export-page.tsx) 选择范围并预览 → [api_exports.py](../backend/app/api_exports.py) 确认预览指纹 → [export_data.py](../backend/app/export_data.py) 构建数据和文件。 |
| 如何排查后端请求 | 从响应头取得 `X-Request-ID` → 对照 [main.py](../backend/app/main.py) 的 `http_request` 事件 → 在[运行日志](../README.md#查看运行日志)中查看路由模板、状态、耗时和错误码。 |

## AI 工作流

1. 在[模型设置](../frontend/src/ai-settings.tsx)保存兼容 Chat Completions 的地址、模型名和 Key。[凭据层](../backend/app/ai_credentials.py)以本地主密钥加密保存 Key。
2. 在[记录整理](../frontend/src/ai-create.tsx)或[规划任务](../frontend/src/ai-planning-create.tsx)中选定字段与原文片段。[材料层](../backend/app/ai_materials.py)与[任务命令](../backend/app/ai_commands.py)预览内容并固定版本，确认后进入队列。
3. [工作者](../backend/app/ai_worker.py)调用用户配置的模型。[提示语](../backend/app/ai_prompts.py)决定输入结构，[结果校验](../backend/app/ai_data.py)核对返回格式和引用。合格候选进入[收件箱](../frontend/src/ai-inbox.tsx)，失败保留任务状态供检查。
4. 用户对照来源修改、采纳或拒绝。采纳重新校验归属和版本，按建议类型通过相应业务命令保存正式内容和依据。[规划采纳逻辑](../backend/app/ai_planning.py)处理行动与复盘两个分支，[AI 集成测试](../backend/tests/test_ai.py)使用测试模型验证管线。

## 逐文件索引

以下路径可点击打开源文件。同一个前端页面可能使用多个后端接口，变更前可参考上面的流程。

### 后端入口与基础设施

| 文件 | 职责 |
| --- | --- |
| [`backend/run.py`](../backend/run.py) | 读取运行配置，初始化日志并以单进程启动 Uvicorn，应用生命周期负责启动迁移。 |
| [`backend/app/__init__.py`](../backend/app/__init__.py) | 将后端应用目录声明为 Python 包。 |
| [`backend/app/main.py`](../backend/app/main.py) | FastAPI 应用工厂，装配路由、生命周期、数据库、AI 工作者、健康检查、请求日志与统一错误响应。 |
| [`backend/app/config.py`](../backend/app/config.py) | 解析仓库根目录下的 `.env` 和 `EDUTOY_` 环境变量，提供数据库路径、网络、AI 和日志配置。 |
| [`backend/app/db.py`](../backend/app/db.py) | 定义 ORM 基类、SQLite 连接参数、会话工厂和 Alembic 迁移入口。 |
| [`backend/app/runtime_logging.py`](../backend/app/runtime_logging.py) | 格式化应用事件为 JSON Lines，管理终端及可选的轮换文件日志。 |
| [`backend/app/security.py`](../backend/app/security.py) | 负责密码哈希、Cookie 会话、CSRF/来源校验和鉴权依赖。 |

### 账号、项目、记录与来源（M1）

| 文件 | 职责 |
| --- | --- |
| [`backend/app/api_m1.py`](../backend/app/api_m1.py) | 注册、登录、退出、项目维护、记录与来源的 HTTP 路由。 |
| [`backend/app/records.py`](../backend/app/records.py) | 按账号读取可访问对象，负责记录创建、幂等写入、版本更新、删除恢复及来源快照。 |
| [`backend/app/models.py`](../backend/app/models.py) | 用户、会话、项目、记录、修订和来源版本的 SQLAlchemy 模型。 |
| [`backend/app/schemas.py`](../backend/app/schemas.py) | 基础 API 的 Pydantic 输入、输出、字段约束与链接校验。 |

### 研究地图、行动与复盘（M2）

| 文件 | 职责 |
| --- | --- |
| [`backend/app/api_m2.py`](../backend/app/api_m2.py) | 研究对象、关系、地图、布局、行动、复盘及候选材料的 HTTP 路由。 |
| [`backend/app/m2_commands.py`](../backend/app/m2_commands.py) | 保存研究对象与关系、复核证据、完成或重开行动、创建与修改复盘。 |
| [`backend/app/m2_common.py`](../backend/app/m2_common.py) | M2 共用的对象归属、版本条件更新、请求幂等、固定版本证据和对外投影。 |
| [`backend/app/m2_queries.py`](../backend/app/m2_queries.py) | 图谱、对象候选、可用证据及上下文等查询。 |
| [`backend/app/models_m2.py`](../backend/app/models_m2.py) | 研究对象、关系、行动、复盘、证据、图谱与修订的表模型。 |
| [`backend/app/schemas_m2.py`](../backend/app/schemas_m2.py) | 地图、方向、关系、行动、复盘及历史的 API 数据结构。 |

### 模型配置、AI 任务与人工采纳（M3–M5-A）

| 文件 | 职责 |
| --- | --- |
| [`backend/app/api_ai.py`](../backend/app/api_ai.py) | 模型配置、连接测试、材料选择、任务及建议的 HTTP 路由。 |
| [`backend/app/ai_credentials.py`](../backend/app/ai_credentials.py) | 管理主密钥与配置版本，对 API Key 加密和解密，对外只返回配置状态。 |
| [`backend/app/ai_materials.py`](../backend/app/ai_materials.py) | 查询候选材料、解析用户选中的字段、保持版本及片段范围，构造可预览输入。 |
| [`backend/app/ai_commands.py`](../backend/app/ai_commands.py) | 创建、取消、重试任务以及拒绝、采纳建议；处理请求幂等与版本冲突。 |
| [`backend/app/ai_worker.py`](../backend/app/ai_worker.py) | 异步运行队列中的任务，向兼容 Chat Completions 的接口发请求并处理超时、取消及结果。 |
| [`backend/app/ai_guardrails.py`](../backend/app/ai_guardrails.py) | 检查任务说明和所选文本，校验模型响应是否包含工具调用，解析候选 JSON 供结构及引用校验。 |
| [`backend/app/ai_prompts.py`](../backend/app/ai_prompts.py) | 按任务类型构造带版本的提示语和所选材料的消息。 |
| [`backend/app/ai_data.py`](../backend/app/ai_data.py) | 投影任务及建议，验证模型返回结构和引用材料、片段与位置。 |
| [`backend/app/ai_planning.py`](../backend/app/ai_planning.py) | 校验行动建议与周复盘输出，执行人工采纳并保存采纳来源。 |
| [`backend/app/models_ai.py`](../backend/app/models_ai.py) | 模型配置、任务、固定输入、建议、事件和规划采纳相关表模型。 |
| [`backend/app/schemas_ai.py`](../backend/app/schemas_ai.py) | API URL 规范化与 AI 配置、材料、任务、候选、引用和采纳的数据结构。 |

### 贡献与成长（M4）

| 文件 | 职责 |
| --- | --- |
| [`backend/app/api_growth.py`](../backend/app/api_growth.py) | 贡献、能力标签、成长实例、材料和上下文的 HTTP 路由。 |
| [`backend/app/growth_commands.py`](../backend/app/growth_commands.py) | 保存贡献、成长和标签，维护或复核依据，显式创建后续行动。 |
| [`backend/app/growth_data.py`](../backend/app/growth_data.py) | 处理成长对象的固定材料、详情与修订输出。 |
| [`backend/app/growth_queries.py`](../backend/app/growth_queries.py) | 成长列表、标签汇总、候选材料、周期材料与对象上下文的查询。 |
| [`backend/app/models_growth.py`](../backend/app/models_growth.py) | 贡献、能力标签、成长实例、固定证据与修订的表模型。 |
| [`backend/app/schemas_growth.py`](../backend/app/schemas_growth.py) | 贡献、能力、理解变化、证据关联与历史的 API 数据结构。 |

### 业务导出（M5-A）

| 文件 | 职责 |
| --- | --- |
| [`backend/app/api_exports.py`](../backend/app/api_exports.py) | 候选对象、导出预览、指纹核对和文件下载接口。 |
| [`backend/app/export_data.py`](../backend/app/export_data.py) | 按选择范围和归属收集业务对象与固定依据，生成 JSON 或安全呈现的 Markdown。 |
| [`backend/app/schemas_exports.py`](../backend/app/schemas_exports.py) | 导出类型、选择范围、预览、下载和候选列表的契约。 |

### 前端入口与共享基础

| 文件 | 职责 |
| --- | --- |
| [`frontend/index.html`](../frontend/index.html) | Vite 页面文档入口和 React 根节点。 |
| [`frontend/src/main.tsx`](../frontend/src/main.tsx) | 挂载 React、Router 和 TanStack Query，并加载全局样式。 |
| [`frontend/src/shell.tsx`](../frontend/src/shell.tsx) | 应用壳层、导航、会话检查、路由和延迟加载。 |
| [`frontend/src/auth.tsx`](../frontend/src/auth.tsx) | 登录、注册与会话到期后的原地重新认证。 |
| [`frontend/src/api.ts`](../frontend/src/api.ts) | 封装同源请求、内存 CSRF、错误信息和记录常用类型。 |
| [`frontend/src/api.generated.ts`](../frontend/src/api.generated.ts) | 由后端 OpenAPI 生成的 TypeScript 接口类型，变更契约后重新生成。 |
| [`frontend/src/common.tsx`](../frontend/src/common.tsx) | 公共对话框、状态与错误提示、离开确认、选择项和 Markdown 展示。 |
| [`frontend/src/style.css`](../frontend/src/style.css) | 应用壳层、基础组件和科研记录的全局样式。 |

### 前端记录、地图与规划

| 文件 | 职责 |
| --- | --- |
| [`frontend/src/projects.tsx`](../frontend/src/projects.tsx) | 项目新建、编辑、归档与恢复。 |
| [`frontend/src/records.tsx`](../frontend/src/records.tsx) | 记录列表和筛选、编辑、导入、来源、版本历史及跨模块入口。 |
| [`frontend/src/map.tsx`](../frontend/src/map.tsx) | React Flow 地图、图节点与连线、布局、局部查看和列表入口。 |
| [`frontend/src/research.tsx`](../frontend/src/research.tsx) | 问题、发现和方向的编辑与详情，关系的创建、编辑与核对。 |
| [`frontend/src/planning.tsx`](../frontend/src/planning.tsx) | “下一步”页面，组织方向池、行动和复盘视图。 |
| [`frontend/src/actions.tsx`](../frontend/src/actions.tsx) | 行动编辑、状态和结项流程，可同时保存结果记录。 |
| [`frontend/src/reflections.tsx`](../frontend/src/reflections.tsx) | 尝试复盘与周期复盘表单、固定材料和复盘详情。 |
| [`frontend/src/m2-shared.tsx`](../frontend/src/m2-shared.tsx) | 通用项目字段、分页、对象和证据选择、历史详情及冲突提示。 |
| [`frontend/src/m2.ts`](../frontend/src/m2.ts) | 地图与规划类型、状态字典、请求标识及时间和证据辅助函数。 |
| [`frontend/src/m2.css`](../frontend/src/m2.css) | 地图、研究对象、行动及复盘页面样式。 |

### 前端 AI 与导出

| 文件 | 职责 |
| --- | --- |
| [`frontend/src/ai-settings.tsx`](../frontend/src/ai-settings.tsx) | 展示与编辑模型接入地址、模型名和密钥状态，支持连接测试和清除配置。 |
| [`frontend/src/ai-create.tsx`](../frontend/src/ai-create.tsx) | 从记录或地图选择材料，预览并提交记录整理、关系或贡献等任务。 |
| [`frontend/src/ai-planning-create.tsx`](../frontend/src/ai-planning-create.tsx) | 选择行动建议和周复盘辅助所用对象及字段，预览并发起任务。 |
| [`frontend/src/ai-inbox.tsx`](../frontend/src/ai-inbox.tsx) | 查看任务状态与建议，显示引用和复核信息，提供取消、重试、采纳及拒绝入口。 |
| [`frontend/src/ai-contribution.tsx`](../frontend/src/ai-contribution.tsx) | 核对 AI 贡献候选、本人参与及固定依据，编辑并提交采纳。 |
| [`frontend/src/ai-planning-review.tsx`](../frontend/src/ai-planning-review.tsx) | 审阅和采纳行动建议，按字段决定周复盘的追加或替换。 |
| [`frontend/src/ai-adoption.tsx`](../frontend/src/ai-adoption.tsx) | 在正式对象详情展示采纳记录和来源，并提供 AI 规划与导出的跨页入口。 |
| [`frontend/src/ai.ts`](../frontend/src/ai.ts) | AI 类型、任务和建议状态字典、请求地址预览等界面辅助逻辑。 |
| [`frontend/src/ai.css`](../frontend/src/ai.css) | AI 配置、材料预览、任务及建议页面样式。 |
| [`frontend/src/export-page.tsx`](../frontend/src/export-page.tsx) | 选择导出格式和范围，预览依据与数量，下载生成文件。 |

### 前端成长页

| 文件 | 职责 |
| --- | --- |
| [`frontend/src/growth-page.tsx`](../frontend/src/growth-page.tsx) | 组织贡献时间线、能力档案和理解变化三个视图及详情。 |
| [`frontend/src/growth-editor.tsx`](../frontend/src/growth-editor.tsx) | 贡献、能力实例和理解变化的表单及跨模块预填。 |
| [`frontend/src/growth-material.tsx`](../frontend/src/growth-material.tsx) | 展示固定材料、正文快照和版本内容。 |
| [`frontend/src/growth-shared.tsx`](../frontend/src/growth-shared.tsx) | 提供成长证据卡、材料选择器和相关业务上下文。 |
| [`frontend/src/growth.ts`](../frontend/src/growth.ts) | 成长类型、状态文案、本地日期和材料引用转换。 |
| [`frontend/src/growth.css`](../frontend/src/growth.css) | 贡献时间线、能力档案、理解变化与成长依据样式。 |

### 数据迁移与维护脚本

| 文件 | 职责 |
| --- | --- |
| [`backend/alembic.ini`](../backend/alembic.ini) | Alembic 配置及迁移目录入口。 |
| [`backend/migrations/env.py`](../backend/migrations/env.py) | 装载 ORM 元数据，配置在线或离线迁移与 SQLite 批处理。 |
| [`backend/migrations/script.py.mako`](../backend/migrations/script.py.mako) | 生成迁移脚本时使用的 Alembic 模板。 |
| [`backend/migrations/versions/0001_m1.py`](../backend/migrations/versions/0001_m1.py) | 创建账号、会话、项目、记录和来源版本的基础表。 |
| [`backend/migrations/versions/0002_m2_research_graph_actions_and_reflections.py`](../backend/migrations/versions/0002_m2_research_graph_actions_and_reflections.py) | 加入研究地图、关系、行动和复盘相关表。 |
| [`backend/migrations/versions/0003_m3_ai_configuration_tasks_and_suggestions.py`](../backend/migrations/versions/0003_m3_ai_configuration_tasks_and_suggestions.py) | 加入 AI 配置、任务、固定输入和建议。 |
| [`backend/migrations/versions/0004_m4_contributions_growth.py`](../backend/migrations/versions/0004_m4_contributions_growth.py) | 加入贡献、能力与成长对象，以及相关历史和依据。 |
| [`backend/migrations/versions/0005_m5a_planning_and_exports.py`](../backend/migrations/versions/0005_m5a_planning_and_exports.py) | 扩展 AI 规划和采纳关联的数据结构。 |
| [`backend/scripts/backup.py`](../backend/scripts/backup.py) | 使用 SQLite 备份接口将配置中的数据库复制到新的指定文件。 |
| [`backend/scripts/check_m5_schema.py`](../backend/scripts/check_m5_schema.py) | 静态比较 M5-A 的模型和迁移声明，无须启动服务或打开实际数据库。 |
| [`backend/scripts/export_openapi.py`](../backend/scripts/export_openapi.py) | 从 FastAPI 应用生成 `backend/openapi.json`，供前端类型生成使用。 |
| [`backend/openapi.json`](../backend/openapi.json) | 生成的 HTTP 接口契约，供前端和开发者查阅。 |

### 项目配置

| 文件 | 职责 |
| --- | --- |
| [`.env.example`](../.env.example) | 本机运行环境变量示例，复制为 `.env` 后按需修改。 |
| [`.gitignore`](../.gitignore) | 排除本地数据、密钥、虚拟环境、依赖与生成产物。 |
| [`AGENTS.md`](../AGENTS.md) | 项目的开发、用户指南、验收及文档更新约定。 |
| [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) | 在 GitHub Actions 自动运行后端依赖、Ruff、pytest 检查与前端构建、桌面及手机浏览器测试。 |
| [`backend/requirements.in`](../backend/requirements.in) | 后端直接依赖清单和版本约束。 |
| [`backend/requirements.txt`](../backend/requirements.txt) | 后端安装使用的锁定依赖清单。 |
| [`backend/pyproject.toml`](../backend/pyproject.toml) | Ruff 的目标 Python 版本、规则、行宽与导入排序配置。 |
| [`backend/pytest.ini`](../backend/pytest.ini) | pytest 的查找与运行参数。 |
| [`frontend/package.json`](../frontend/package.json) | npm 依赖及启动、构建、类型、格式、契约生成和端到端测试脚本。 |
| [`frontend/package-lock.json`](../frontend/package-lock.json) | 锁定前端依赖树，`npm ci` 按此安装。 |
| [`frontend/tsconfig.json`](../frontend/tsconfig.json) | 前端源码与测试的 TypeScript 编译选项。 |
| [`frontend/vite.config.ts`](../frontend/vite.config.ts) | 注册 React 插件，并配置开发、预览时的 `/api` 转发目标。 |

### 后端测试

| 文件 | 职责 |
| --- | --- |
| [`backend/tests/conftest.py`](../backend/tests/conftest.py) | 创建供测试使用的独立临时数据库与应用客户端等公用夹具。 |
| [`backend/tests/mock_model_server.py`](../backend/tests/mock_model_server.py) | 仅供测试的本机 HTTP 模拟模型，提供正常、引用错误、超时等固定响应。 |
| [`backend/tests/test_records.py`](../backend/tests/test_records.py) | 账号会话、归属隔离、记录和来源快照、导入、并发与数据库恢复检查。 |
| [`backend/tests/test_m2.py`](../backend/tests/test_m2.py) | 地图关系、固定证据、行动和复盘，以及旧库迁移和分页行为。 |
| [`backend/tests/test_ai.py`](../backend/tests/test_ai.py) | 模型配置与任务生命周期、选材、输出引用、故障及采纳冲突。 |
| [`backend/tests/test_growth.py`](../backend/tests/test_growth.py) | 贡献与成长、能力标签、固定依据、AI 贡献候选和升级路径。 |
| [`backend/tests/test_planning_ai.py`](../backend/tests/test_planning_ai.py) | 行动建议与周复盘辅助的选材、验证、采纳和错误处理。 |
| [`backend/tests/test_exports.py`](../backend/tests/test_exports.py) | JSON/Markdown 导出的选择范围、固定版本、预览冲突与归属隔离。 |
| [`backend/tests/test_m5_migration.py`](../backend/tests/test_m5_migration.py) | 验证 M4 数据升级到 M5-A 后的迁移与数据保留。 |
| [`backend/tests/test_runtime_logging.py`](../backend/tests/test_runtime_logging.py) | 核对请求日志的 ID 和安全字段，确保内部异常只记录类型而不记录原文。 |

### 前端端到端测试

| 文件 | 职责 |
| --- | --- |
| [`frontend/playwright.config.ts`](../frontend/playwright.config.ts) | 测试桌面与窄屏尺寸，启动独立前端、后端和模拟模型，按批次创建临时库。 |
| [`frontend/e2e/records.spec.ts`](../frontend/e2e/records.spec.ts) | 记录闭环、账号隔离、来源、归档、Markdown、会话与冲突。 |
| [`frontend/e2e/m2.spec.ts`](../frontend/e2e/m2.spec.ts) | 研究地图、跨项目行动、复盘、布局与恢复。 |
| [`frontend/e2e/ai.spec.ts`](../frontend/e2e/ai.spec.ts) | 模型设置、任务、草稿与引用核对、取消拒绝和关系采纳。 |
| [`frontend/e2e/growth.spec.ts`](../frontend/e2e/growth.spec.ts) | 贡献、能力和理解变化流程及 AI 候选的人工核对。 |
| [`frontend/e2e/planning-export.spec.ts`](../frontend/e2e/planning-export.spec.ts) | 行动与复盘建议采纳，以及 JSON/Markdown 预览和下载。 |

## 开发时同步检查

- 接口变化时，更新请求或响应模型并重新生成 OpenAPI 与前端类型。命令见 [README 的开发检查](../README.md#开发检查)。
- 持久化结构变化时，提交迁移并用独立临时 SQLite 验证旧库和新库。备份数据库时，另行保存模型主密钥。
- 用户流程变化时，同步更新[功能指南](FEATURE_GUIDE.md)和[功能用例](FUNCTIONAL_TESTS.md)，并在[开发进度](DEVELOPMENT_PROGRESS.md)记录实际验证范围。
