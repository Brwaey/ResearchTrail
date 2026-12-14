# ResearchTrail · InnoJudge 部署与发布

[应用](https://innojudge.ecnu.edu.cn/skill/public/18085/ResearchTrail/) · [就绪](https://innojudge.ecnu.edu.cn/skill/public/18085/api/v1/health/ready) · [用户测试表](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/user-test.html) · [答辩页](https://innojudge.ecnu.edu.cn/skill/public/18085/assets/defense.html)

按[第 212 页](https://bettermorn.github.io/IntelligentSWEPractice/courseware/212)和[发布检查单](https://github.com/bettermorn/IntelligentSWEPractice/blob/3b40cb09c7e08efb51900a3e7afead531b0dc1d9/courseware/pages/part5deploy.md)整理。参考课程给出的[健康助手](https://github.com/bettermorn/AIAgent/blob/main/code/IndustryAgent/HealthAssistant/deployment.md)和[风电运维](https://github.com/bettermorn/AIAgent/blob/main/code/IndustryAgent/WindOnMAgent/deployment.md)部署示例。

## 运行边界

浏览器经 HTTPS 访问 InnoJudge。现有 Nginx 将 `/skill/public/18085/` 后的路径转发给 `127.0.0.1:18085`。一个 Uvicorn 进程负责 React 构建产物、FastAPI、SQLite 会话与进程内 AI 队列。服务不依赖 Docker、外部数据库或单独的前端开发服务器。单机方便课堂运行和备份，重启时会短暂不可用，不能同时启动多个服务进程共享队列。

| 项 | 本次配置 | 校验方式 |
|---|---|---|
| 主机 | Ubuntu 24.04.3，Python 3.12.3，Node.js 24.24.0 仅用于构建 | `backend/.venv/bin/python -V`、`node -v`、`df -h .` |
| 进程 | 用户服务 `researchtrail.service`，失败后重启，文件权限掩码 0077 | `systemctl --user is-enabled researchtrail`、`loginctl show-user "$USER" -p Linger` |
| 路由 | 客户端页面增加 `ResearchTrail/`，静态资源、Cookie 和 API 只用数字前缀 | 旧链接保留查询参数，`/assets/` 缺失资源必须返回 404 |
| 数据 | `data/edutoy.sqlite3`，迁移 head 当前为 `0005_m5a`，主密钥首次配置后生成 | [备份程序](../../backend/scripts/backup.py)，就绪接口核对数据库修订 |
| 安全 | 来源限定 HTTPS 域名，Secure、HttpOnly、SameSite=Lax，已登录写请求须带 CSRF | [部署测试](../../backend/tests/test_public.py)。同域子路径不能隔离不可信的同源程序，演示账号只放虚构数据 |
| AI | 按用户配置，模型出站仅限公网 HTTPS，默认时限 120 秒 | 无凭据也能手动使用。真实服务商、费用和数据保留期由使用者另核实 |
| 日志 | journal 与 `data/logs/yanji.log`，5 MiB 轮转、保留 3 份 | 用 `X-Request-ID` 对应请求，勿收集正文、密钥和 Cookie |

## 从代码到运行

在已由平台配置上述端口转发的服务器上，使用部署用户，将包含本轮改动的工作树放在 `~/ResearchTrail`。环境需安装 Git、uv、Python 3.12、Node.js 24、npm、Chromium 及运行库。项目根目录有 `.env` 时先核对是否覆盖数据、主密钥或日志路径。不要直接加载不明环境文件。新环境可先用 `npm --prefix frontend exec -- playwright install chromium` 下载浏览器，也可指定本机已安装的 Chromium 可执行文件。

1. 记录版本、变更范围和维护窗口。更新前完成[备份](../../deploy/README.md)，保存上一个可回退的源代码版本、依赖锁文件、配置和制品。首次部署无旧数据时跳过备份。
2. 按[安装与运行命令](../../deploy/README.md)准备虚拟环境、依赖和浏览器。执行[质量检查](code_quality.md)，验证失败先修复，不要覆盖现网入口。
3. 单独发布前端运行 `bash deploy/publish_frontend.sh`。脚本在临时目录产出带前缀的 Vite 构建、互测表和答辩材料，先跑规则测试与课堂页面浏览器检查。保留上版入口和原有哈希资源，先复制资源再替换入口。仅前端更新无需重启 API。
4. 首次安装或后端、单元文件有变动时，安装[服务文件](../../deploy/researchtrail.service)并重新加载 systemd。启动自动迁移，失败查日志，禁止删除数据库重试。
5. 检查公开 HTTPS 入口及接口。脚本仅使用 GET，对未登录的个人信息接口预期 401。输出的哈希前缀用于比较前后制品，不代表性能指标。

```bash
python3 code/backend/check_deployment.py
systemctl --user status researchtrail --no-pager
journalctl --user -u researchtrail -n 30 --no-pager
```

## 发布检查单

| 阶段 | 本轮可核对的证据 | 仍需单独确认 |
|---|---|---|
| A 准备 | [代码评审](code_review.md)、[测试批次](code_quality.md)、前端资源指纹 | 人工评审签字、正式发布负责人及时间窗口、依赖漏洞审计 |
| B 配置 | 现网端口、来源、密钥路径、Cookie 测试、无共享模型密钥 | 服务商条款与敏感数据授权 |
| C 数据库 | 在线一致性备份，在独立临时目录恢复副本，完整性为 ok、外键检查无错误，未变更表结构 | 异机恢复与密钥联合恢复演练 |
| D 基础设施 | 回环监听、HTTPS 可访问、用户服务启用、linger=yes | 上游证书续期、平台防火墙及告警由平台方管理，未独立验收 |
| E 发布执行 | 静态文件先行，最后替换入口。保存上一版入口和课堂页 | 无多实例灰度与自动回滚，本次未改变 API |
| F 发布验证 | 桌面与手机浏览器、匿名 401、错误资源 404、存活与就绪。写入测试使用隔离库 | 真实模型、并发压力及人工交叉用户评价 |
| G 完成 | 更新变更记录、制品指纹、已知限制与回退步骤；用测试表追踪用户反馈 | 复测实际问题后再关闭，课程答辩前核对线上版本 |

## 回退和故障处理

- **页面空白或资源 404**　先看浏览器首个失败路径，检查 `index.html` 的资源前缀和 JS 是否同一批。将发布脚本打印的旧目录赋给 `previous`。在项目根目录执行下列命令，保留哈希资源，避免旧浏览器找不到已加载版本的后续文件。首次新增的课堂页如需撤下，单独移入私有备份目录。
- **502 或就绪失败**　先查服务状态、回环端口与 journal，再核对迁移、文件权限和磁盘。若后端变更，切换回上版代码和依赖。仅在数据库与旧版兼容时直接重启。
- **数据库不兼容**　先停止写入，另存故障现场及密钥，确认恢复点之后的新增业务如何补回。按[恢复步骤](../../README.md#数据位置与备份恢复)在隔离目录检查备份，确认权限、外键、迁移版本及密钥对应后再切换。禁止在运行中覆盖库文件。服务恢复后复验账号隔离、记录、引用及导出。
- **模型超时或失败**　先看任务错误与配置状态，手动记录仍可用。重试可能产生新费用，不能自行假设服务商已停止处理。

```bash
set -e
test -s "${previous:?请指定上次发布打印的备份目录}/index.html"
for file in user-test.html defense.html defense.pdf; do
  if test -f "$previous/$file"; then cp "$previous/$file" frontend/dist/assets/; fi
done
cp "$previous/index.html" frontend/dist/index.rollback
mv frontend/dist/index.rollback frontend/dist/index.html
curl -fsS https://innojudge.ecnu.edu.cn/skill/public/18085/api/v1/health/ready
```

回退到首次增加课堂页之前的版本时，只验证当时存在的页面。当前版本使用完整只读检查脚本。
