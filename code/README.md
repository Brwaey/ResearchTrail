# 代码导航

按[课程第 23 页](https://bettermorn.github.io/IntelligentSWEPractice/courseware/23)分层。已有服务入口保持原位以兼容本地、CI 和线上路径。以下目录保存本轮可独立执行的实现，主程序直接导入示例和号码规则，不复制两份应用代码。

| 分层 | 课程目录中的实现 | 现有应用入口 |
|---|---|---|
| 后端 | [课堂页面构建](backend/build_course.py)、[只读部署验证](backend/check_deployment.py) | [服务与路由](../backend/app/main.py)、[公开部署](../backend/serve_public.py)、[迁移](../backend/migrations/) |
| 前端 | [示例草稿](frontend/record-examples.ts)、[互测表模板](frontend/user-test.html) | [路由](../frontend/src/main.tsx)、[科研记录](../frontend/src/records.tsx)、[发送前提示](../frontend/src/ai-disclosure.tsx) |
| 纯逻辑 | [号码识别与隐去](core_engine/privacy.ts)，无网络、数据库及框架依赖 | [单元测试](../tests/unit/privacy.test.mjs)。模型引用校验依赖业务对象，保留在[服务层](../backend/app/ai_data.py)。 |

[课程交付索引](../docs/course.md) · [全项目逐文件指南](../docs/CODE_GUIDE.md)
