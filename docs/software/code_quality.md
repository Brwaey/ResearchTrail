# 工程检查与复现

2026-12-14 于 Ubuntu 24.04、Python 3.12.3、Node.js 24.24.0、Chromium headless shell 运行。基线 `95bd362` 加本轮工作树。自动化写入使用临时 SQLite、独立测试密钥和虚构材料，模型由本地测试服务模拟。课堂页另对线上制品执行浏览器检查。

| 范围 | 本轮结果与含义 |
|---|---|
| [后端](../../backend/tests/) | pytest 107 项通过，1 条 Starlette 测试客户端依赖弃用警告。涵盖会话、隔离、事务、迁移、导出和 AI 结构校验。 |
| [本地号码规则](../tests/unit/README.md) | Node 3 项通过。覆盖常用格式、多个匹配、重复替换以及短数字误报边界。 |
| [应用回归](../tests/integration/README.md) | Chromium 桌面和手机各 16 项，共 32 项通过。含窄屏选材、草稿保存、冲突与取消。详见[批次记录](../FUNCTIONAL_TESTS.md#run-course-20261214-01)。 |
| 工程检查 | TypeScript、带前缀 Vite 构建、Ruff 检查及格式核对。前端格式核对限本轮改动文件。 |
| 课堂工具 | 1366×768 和 375×812 均通过本地及 HTTPS 检查。验证 33 题、统计、草稿往返、Markdown 和 8 页翻页。 |
| 线上与备份 | 首页、旧入口、深层刷新、JS/CSS、就绪与存活符合预期。匿名身份 401，缺失资源 404。备份副本完整性 ok、外键零错误、迁移 0005_m5a。 |

## 复现

按[安装说明](../../README.md#本地安装与启动)准备依赖，Playwright 需 Chromium。若使用本机已有浏览器，把可执行文件绝对路径赋给环境变量 `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH`。以下命令从仓库根目录运行，避免默认构建覆盖部署目录。

```bash
set -e
export PATH="$PWD/frontend/.cache/node24/bin:$PATH"
mkdir -p frontend/.cache
export EDUTOY_LOG_PATH="$PWD/frontend/.cache/regression.log"
(
  cd backend
  .venv/bin/ruff check app scripts tests migrations run.py serve_public.py ../code/backend
  .venv/bin/ruff format --check app scripts tests migrations run.py serve_public.py ../code/backend
  .venv/bin/python -m pytest -q
)
npm --prefix frontend run build -- --base=/skill/public/18085/ --outDir=.cache/verify
node --test tests/unit/*.test.mjs
npm --prefix frontend run test:e2e
python3 code/backend/check_structure.py
python3 code/backend/build_course.py
node tests/integration/course.cjs
python3 code/backend/check_deployment.py
COURSE_URL=https://innojudge.ecnu.edu.cn/skill/public/18085/assets/ node tests/integration/course.cjs
```

本轮线上文件的 SHA-256 前 12 位分别为首页 `81cec0509734`、学生表 `a2d4c961a4af`、演示页 `d73ab600dfed`、PDF `9eecc0cdd2ab`。PDF 已逐字节哈希比对。指纹用于核对本次部署，后续重新构建可能变化。

[CI 配置](../../.github/workflows/ci.yml)运行本地检查，不访问课程服务器。真实模型质量、并发容量、真机与无障碍体验、交叉测试和人工评审仍需独立验证。详见[自查记录](code_review.md)和[部署手册](deployment.md)。
