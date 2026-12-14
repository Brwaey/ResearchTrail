"""Serve the built SPA and API behind InnoJudge's path-stripping proxy."""

import socket
import sys
from ipaddress import ip_address

import uvicorn
from fastapi import HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import ROOT, Settings
from app.main import create_app
from app.runtime_logging import runtime_logging


def public_connections_only(event, args):
    # Check the actual destination after DNS resolution. Only this server process
    # installs the hook, so local development can still use a local model.
    if event != "socket.connect":
        return
    sock, address = args
    if sock.family in (socket.AF_INET, socket.AF_INET6):
        ip = ip_address(address[0])
        ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_global or ip.is_multicast:
            raise PermissionError("Public deployment requires a public model endpoint")


def public_app(settings: Settings):
    dist = ROOT / "frontend" / "dist"
    index = dist / "index.html"
    prefix = f"/skill/public/{settings.port}"
    if f'src="{prefix}/assets/' not in index.read_text(encoding="utf-8"):
        raise RuntimeError(f"Rebuild frontend with --base={prefix}/")

    app = create_app(settings)
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.api_route("/{page:path}", methods=["GET", "HEAD"], include_in_schema=False)
    def spa(page: str, request: Request):
        # Without a trailing slash Nginx forwards the original URI unchanged.
        if page == prefix.lstrip("/"):
            return RedirectResponse(prefix + "/", status_code=308)
        routes = {"", "login", "records", "map", "next", "growth", "settings"}
        if page == "ResearchTrail":
            page = ""
        if not page.startswith("ResearchTrail/"):
            if page.split("/", 1)[0] not in routes:
                raise HTTPException(404)
            target = prefix + "/ResearchTrail/" + page
            if request.url.query:
                target += "?" + request.url.query
            return RedirectResponse(target, status_code=307)
        if page.split("/", 2)[1] not in routes:
            raise HTTPException(404)
        return FileResponse(index, headers={"X-Frame-Options": "SAMEORIGIN"})

    return app


if __name__ == "__main__":
    settings = Settings(host="127.0.0.1", secure_cookie=True)
    sys.addaudithook(public_connections_only)
    with runtime_logging(settings):
        uvicorn.run(
            public_app(settings),
            host=settings.host,
            port=settings.port,
            root_path=f"/skill/public/{settings.port}",
            workers=1,
            access_log=False,
        )
