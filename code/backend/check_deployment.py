"""Read-only HTTPS smoke check for the ResearchTrail deployment."""

import argparse
import hashlib
import json
import re
from urllib.error import HTTPError
from urllib.request import urlopen

DEFAULT = "https://innojudge.ecnu.edu.cn/skill/public/18085/"


def check(base):
    base = base.rstrip("/") + "/"

    def fetch(path, expected=200):
        try:
            response = urlopen(base + path, timeout=15)
        except HTTPError as exc:
            response = exc
        with response:
            if response.status != expected or not response.url.startswith(base):
                raise RuntimeError(f"{path}: unexpected {response.status} at {response.url}")
            body = response.read()
            print(response.status, path or "/", hashlib.sha256(body).hexdigest()[:12])
            return body

    home = fetch("ResearchTrail/")
    if b"<title>ResearchTrail</title>" not in home or fetch("") != home:
        raise RuntimeError("Unexpected homepage or redirect")
    if fetch("ResearchTrail/records/new") != home:
        raise RuntimeError("SPA fallback failed")
    assets = re.findall(r'(?:src|href)="[^"]*/assets/([\w.-]+)"', home.decode())
    if not all(any(a.endswith(ext) for a in assets) for ext in (".js", ".css")):
        raise RuntimeError("Missing production assets")
    for asset in assets:
        body = fetch("assets/" + asset)
        if not body or body == home:
            raise RuntimeError(f"Missing file: {asset}")
    if json.loads(fetch("api/v1/health/live")).get("status") != "ok":
        raise RuntimeError("Liveness failed")
    ready = json.loads(fetch("api/v1/health/ready"))
    if ready.get("status") != "ready" or not ready.get("schema"):
        raise RuntimeError("Database not ready")
    fetch("api/v1/auth/me", 401)
    fetch("assets/missing-course-check.js", 404)
    for file, title in [("user-test", "交叉用户测试"), ("defense", "模拟答辩")]:
        if title.encode() not in fetch(f"assets/{file}.html"):
            raise RuntimeError(f"Missing course page: {file}")
    print("Schema", ready["schema"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=DEFAULT)
    check(parser.parse_args().base)
