"""Regression checks for the InnoJudge deployment, independent of a real frontend build."""

import socket

import pytest
from fastapi.testclient import TestClient

import serve_public
from app.config import Settings

PREFIX = "/skill/public/18085"
ORIGIN = "https://innojudge.ecnu.edu.cn"


def test_public_routes_and_sessions(tmp_path, monkeypatch):
    dist = tmp_path / "frontend" / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "assets" / "app.js").write_text("void 0")
    (dist / "index.html").write_text(f'<script src="{PREFIX}/assets/app.js"></script>')
    monkeypatch.setattr(serve_public, "ROOT", tmp_path)
    settings = Settings(
        db_path=str(tmp_path / "test.sqlite3"),
        ai_key_path=str(tmp_path / "test.key"),
        ai_worker_enabled=False,
        secure_cookie=True,
        origins=ORIGIN,
        port=18085,
    )
    credentials = {"username": "deployment_test", "password": "temporary-password"}
    with TestClient(
        serve_public.public_app(settings),
        base_url=ORIGIN,
        root_path=PREFIX,
        headers={"Origin": ORIGIN},
    ) as client:
        redirect = client.get(PREFIX + PREFIX, follow_redirects=False)
        assert redirect.status_code == 308 and redirect.headers["location"] == PREFIX + "/"
        home = PREFIX + "/ResearchTrail/"
        assert client.get(PREFIX + "/").url.path == home
        assert client.get(PREFIX + "/ResearchTrail").url.path == home
        legacy = client.get(PREFIX + "/records/new?project=demo")
        assert str(legacy.url) == ORIGIN + home + "records/new?project=demo"
        assert legacy.text == (dist / "index.html").read_text()
        assert client.get(home + "map").status_code == 200
        assert client.get(PREFIX + "/assets/app.js").text == "void 0"
        assert client.get(PREFIX + "/assets/missing.js").status_code == 404
        assert client.get(PREFIX + "/api/v1/missing").status_code == 404
        auth = PREFIX + "/api/v1/auth/"
        assert (
            client.post(auth + "login", headers={"Origin": "https://example.org"}).status_code
            == 403
        )
        result = client.post(auth + "register", json={**credentials, "display_name": "部署测试"})
        assert result.status_code == 201
        cookie = result.headers["set-cookie"]
        assert f"Path={PREFIX}/;" in cookie and "HttpOnly" in cookie and "Secure" in cookie
        assert client.get(auth + "me").status_code == 200
        assert client.post(auth + "logout").status_code == 403
        headers = {"X-CSRF-Token": result.json()["csrf_token"]}
        assert client.post(auth + "logout", headers=headers).status_code == 204
        assert "yanji_session" not in client.cookies
        assert client.get(auth + "me").status_code == 401
        assert client.post(auth + "login", json=credentials).status_code == 200


@pytest.mark.parametrize("host", ["127.0.0.1", "10.0.0.1", "::1", "::ffff:127.0.0.1"])
def test_local_model_connections_blocked(host):
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family) as sock, pytest.raises(PermissionError):
        serve_public.public_connections_only("socket.connect", (sock, (host, 443)))
