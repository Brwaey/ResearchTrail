# ResearchTrail 课程交付索引

[打开研迹](https://innojudge.ecnu.edu.cn/skill/public/18085/ResearchTrail/) · [33 项互测表](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/user-test.html) · [在线答辩](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/defense.html) · [下载演示 PDF](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/defense.pdf)

## 本周怎么用

1. **部署检查**　按[第 212 页](https://bettermorn.github.io/IntelligentSWEPractice/courseware/212)核对[发布清单与回退方案](software/deployment.md)。从仓库根目录执行 `python3 code/backend/check_deployment.py`，检查 18085 的真实 HTTPS 入口。写入、断网和错误恢复使用独立环境。
2. **12 月 24 日用户测试**　按[第 209 页](https://bettermorn.github.io/IntelligentSWEPractice/courseware/209)准备。先让体验者看作品并描述用途，再打开[学生表](../tests/ResearchTrail_demo_user_test.md)。五组共 33 项，产品价值 5、界面设计 4、视觉设计 4、通用可用性 9、智能体专项 11。每个结论附可复核证据。[自查提纲](tests/rehearsal.md)供观察者使用。在线表无自动保存，退出前下载 JSON，继续时导入，最终导出 Markdown。原始答卷和截图私下保存。
3. **模拟答辩**　跟随[讲稿与问答](report.md)计时，介绍 8 分钟、现场操作 2 分钟、问答 5 分钟。演示前核对虚构案例、网络和授权范围。备好[离线 PDF](../汇报材料/ResearchTrail_模拟答辩.pdf)和[原型截图](software/prototype/README.md)。无模型凭据时停在发送前预览。

截至 2026-12-14，自动化检查和线上访问结果见[质量报告](software/code_quality.md)。真实用户评价与真实模型语义质量尚未验收。不能用自动化数量填写学生表。

## 第 23 页结构核对

| 课程目录 | 本项目的可核对材料 |
|---|---|
| docs/requirements | [问题定义](requirements/problem_definition.md)、[功能需求](requirements/functional_spec.md)、[非功能需求](requirements/nonfunctional_spec.md)、[用户故事与验收](requirements/user_stories.md) |
| docs/algorithm | [调研、论文与设计取舍](algorithm/research.md) |
| docs/software | [原型](software/prototype/)、[技术架构](software/architecture.md)、[质量](software/code_quality.md)、[评审](software/code_review.md)、[部署](software/deployment.md) |
| docs/mgmt | [沟通](mgmt/communication_mgmt_plan.md)、[风险](mgmt/risk_mgmt_plan.md) |
| docs/retrospection | [12 月 14 日复盘](retrospection/2026-12-14.md) |
| code | [代码映射](../code/README.md)。课堂构建与验证、示例及本地规则分别在 [backend](../code/backend/)、[frontend](../code/frontend/)、[core_engine](../code/core_engine/)。保留现有 [FastAPI](../backend/app/) 与 [React](../frontend/src/) 根目录，避免变更线上服务路径。 |
| tests | [单元](../tests/unit/)、[集成](../tests/integration/)、[学生表](../tests/ResearchTrail_demo_user_test.md)。另有[后端回归](../backend/tests/)、[浏览器回归](../frontend/e2e/)与[用例及执行记录](FUNCTIONAL_TESTS.md)。 |

执行 `python3 code/backend/check_structure.py` 可检查交付文件、上述相对链接和两份表的题号。内容是否满足课堂评价需人工核对。

课件页面若无法直接打开，可查看教师仓库的固定版本。对应[第 23 页原文](https://github.com/bettermorn/IntelligentSWEPractice/blob/3b40cb09c7e08efb51900a3e7afead531b0dc1d9/courseware/pages/part1analyze.md#L432)、[33 项判据](https://github.com/bettermorn/IntelligentSWEPractice/blob/3b40cb09c7e08efb51900a3e7afead531b0dc1d9/courseware/pages/part4test.md#L690)、[部署示例](https://github.com/bettermorn/IntelligentSWEPractice/blob/3b40cb09c7e08efb51900a3e7afead531b0dc1d9/courseware/pages/part5deploy.md#L35)和[发布检查单](https://github.com/bettermorn/IntelligentSWEPractice/blob/3b40cb09c7e08efb51900a3e7afead531b0dc1d9/courseware/pages/part5deploy.md#L1601)。
