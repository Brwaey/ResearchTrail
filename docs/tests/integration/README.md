# 集成测试说明

从仓库根目录执行。准备 Python 3.12 虚拟环境与 npm 锁定依赖，参考[安装指南](../../../README.md#本地安装与启动)。桌面、手机的 Playwright 测试自建独立数据库和密钥，使用本地模拟模型；测试端口 5174、8001、8099 需空闲。不把真实 API Key 和研究记录用作测试材料。

```bash
(cd backend && .venv/bin/python -m pytest -q)
npm --prefix frontend run test:e2e
python3 code/backend/build_course.py
node tests/integration/course.cjs
```

| 编号 | 触发和预期 | 自动化入口 |
|---|---|---|
| IT-01 | 子路径访问、旧查询重定向、注册、CSRF、退出。错来源拒绝，退出后 401 | [test_public.py](../../../backend/tests/test_public.py) |
| IT-02 | 示例编辑、脱敏、保存和刷新。请求无被隐去的值，失败保留输入，过期原地重登 | [records.spec.ts](../../../frontend/e2e/records.spec.ts) |
| IT-03 | 模拟专业判断和虚构号码。预览两种提示，未配置模型无法提交，长标题不撑宽页面 | [privacy.spec.ts](../../../frontend/e2e/privacy.spec.ts) |
| IT-04 | 模型返回、引用复核、冲突、拒绝、取消、重试；失败时保留人工输入 | [ai.spec.ts](../../../frontend/e2e/ai.spec.ts)、[test_ai.py](../../../backend/tests/test_ai.py) |
| IT-05 | 地图关系、贡献、周复盘和导出。核对变化提示、固定引用和账户边界 | [其余浏览器脚本](../../../frontend/e2e/)、[后端测试](../../../backend/tests/) |
| IT-06 | 1366 与 375 像素宽度，填写两题、保存导入、检查导出 33 行及统计、翻完 8 页 | [course.cjs](../../../tests/integration/course.cjs) |

默认用 Playwright 安装的 Chromium；已有可执行文件可以设 `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH`。用 `COURSE_URL=https://innojudge.ecnu.edu.cn/skill/public/18085/assets/ node tests/integration/course.cjs` 可在公开页面复查课堂工具。填写只在浏览器内存和本地下载文件中发生。
