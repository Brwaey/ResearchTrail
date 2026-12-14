# 研迹在 InnoJudge 上的部署

[打开 ResearchTrail](https://innojudge.ecnu.edu.cn/skill/public/18085/ResearchTrail/) · [数据库就绪检查](https://innojudge.ecnu.edu.cn/skill/public/18085/api/v1/health/ready)

服务使用当前用户的 systemd，工作目录为 `~/ResearchTrail`。页面地址以 `/skill/public/18085/ResearchTrail/` 开头，旧页面地址会自动跳转并保留查询参数。API、静态文件和 Cookie 仍使用 `/skill/public/18085/` 前缀。现有 Nginx 去掉数字端口前缀后转发到 `127.0.0.1:18085`。无需单独运行 Vite 或修改共享 Nginx。此实例开放账号注册，未配置共享模型凭据。模型由用户配置，只允许连接公网 HTTPS 端点。同一域名下的其他应用共享浏览器来源，路径限定 Cookie 不能提供独立域名的安全隔离。

[完整部署手册、发布检查单和回退步骤](../docs/software/deployment.md)

## 检查和维护

```bash
cd ~/ResearchTrail
systemctl --user status researchtrail --no-pager
journalctl --user -u researchtrail -n 30 --no-pager
curl -fsS https://innojudge.ecnu.edu.cn/skill/public/18085/api/v1/health/ready
```

就绪响应应含 `"status":"ready"`。本次迁移为 `0005_m5a`。重启使用 `systemctl --user restart researchtrail`，停止使用 `systemctl --user stop researchtrail`。启动和数据库迁移需要几秒钟。此用户已启用 linger，退出 SSH 后服务继续运行。

## 更新与重建

先保留本地部署改动并备份，再更新代码。当前数据库在 `data/edutoy.sqlite3`，日志在 `data/logs/yanji.log`。首次保存模型配置后还需单独妥善备份 `data/ai-master.key`。SQLite 备份不含此文件。恢复步骤见[项目说明](../README.md#数据位置与备份恢复)。

```bash
cd ~/ResearchTrail
umask 077
backend/.venv/bin/python backend/scripts/backup.py "backups/yanji-$(date -u +%Y%m%dT%H%M%SZ).sqlite3"
```

在包含本目录部署代码的工作树中运行以下命令。需要 Python 3.12、uv、Node.js 24 和 npm。本机在 `frontend/.cache/node24/bin` 留有构建用的 Node.js 24。首次安装可跳过上面的备份。

```bash
set -e
cd ~/ResearchTrail
export PATH="$PWD/frontend/.cache/node24/bin:$PATH"
test -x backend/.venv/bin/python || uv venv --python 3.12 backend/.venv
uv pip install --python backend/.venv/bin/python -r backend/requirements.txt
npm --prefix frontend ci --no-audit --no-fund
# 新主机运行一次。已有 Chromium 时也可以设置 PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH
(cd frontend && npm exec -- playwright install chromium)
bash deploy/publish_frontend.sh
install -Dm644 deploy/researchtrail.service ~/.config/systemd/user/researchtrail.service
systemctl --user daemon-reload
systemctl --user enable researchtrail
systemctl --user restart researchtrail
curl -fsS --retry 12 --retry-delay 1 --retry-connrefused https://innojudge.ecnu.edu.cn/skill/public/18085/api/v1/health/ready
```

发布后运行 `python3 code/backend/check_deployment.py` 检查 HTTPS 页面、静态资源和 API。直接运行默认的 `npm run build` 会覆盖在线目录，缺少子路径前缀。若更换端口，同步修改服务文件、构建参数和检查地址。部署回归可在 `backend` 中运行 `.venv/bin/python -m pytest -q tests/test_public.py`，它使用临时数据库。
