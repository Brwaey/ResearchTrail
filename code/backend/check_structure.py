"""Check required course artifacts, index links and student/observer question IDs."""

import re
from urllib.parse import unquote, urlsplit

from build_course import ROOT, questions

REQUIRED = """
docs/course.md docs/report.md docs/defense.html 汇报材料/ResearchTrail_模拟答辩.pdf
docs/requirements/problem_definition.md docs/requirements/functional_spec.md
docs/requirements/nonfunctional_spec.md docs/requirements/user_stories.md
docs/algorithm/research.md docs/software/prototype/index.html docs/software/architecture.md
docs/software/code_quality.md docs/software/code_review.md docs/software/deployment.md
docs/mgmt/communication_mgmt_plan.md docs/mgmt/risk_mgmt_plan.md
docs/retrospection/2026-12-14.md docs/tests/rehearsal.md
code/backend/check_deployment.py code/frontend/record-examples.ts code/core_engine/privacy.ts
backend/app/main.py frontend/src/main.tsx tests/unit/privacy.test.mjs
tests/integration/course.cjs tests/ResearchTrail_demo_user_test.md
""".split()


def check():
    missing = []
    for name in REQUIRED:
        path = ROOT / name
        if not path.is_file() or not path.stat().st_size:
            missing.append(name)
            continue
        if path.suffix != ".md":
            continue
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            url = urlsplit(link.removeprefix("<").removesuffix(">"))
            if not url.scheme and url.path and not (path.parent / unquote(url.path)).exists():
                missing.append(f"{name} -> {link}")
    if missing:
        raise ValueError("Missing course artifacts or targets:\n" + "\n".join(missing))
    observer = (ROOT / "docs/tests/rehearsal.md").read_text(encoding="utf-8")
    ids = re.findall(r"^\|\s*([PIVHA]\d+)\s*\|", observer, re.MULTILINE)
    if ids != [row[0] for row in questions()]:
        raise ValueError("Student and observer IDs differ")
    print(f"Checked {len(REQUIRED)} artifacts, local links and {len(ids)} matching IDs")


if __name__ == "__main__":
    check()
