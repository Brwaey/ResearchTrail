"""Build standalone classroom pages from the repository's assessment and talk."""

import argparse
import json
import re
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[2]
GROUPS = {"P": 5, "I": 4, "V": 4, "H": 9, "A": 11}


def questions():
    sheet = (ROOT / "tests/ResearchTrail_demo_user_test.md").read_text(encoding="utf-8")
    rows = []
    for line in sheet.splitlines():
        cells = [s.strip() for s in line.strip().strip("|").split("|")]
        if len(cells) == 7 and re.fullmatch(r"[PIVHA]\d+", cells[0]):
            rows.append(cells[:3])
    expected = [f"{g}{n}" for g, count in GROUPS.items() for n in range(1, count + 1)]
    if [q[0] for q in rows] != expected or not all(all(row) for row in rows):
        raise ValueError("Check the 33 question IDs, prompts and criteria in the student form")
    return rows


def build(out: Path):
    template = (ROOT / "code/frontend/user-test.html").read_text(encoding="utf-8")
    data = json.dumps(questions(), ensure_ascii=False).replace("<", r"\u003c")
    if template.count("__QUESTIONS__") != 1:
        raise ValueError("Missing question slot")
    out.mkdir(parents=True, exist_ok=True)
    (out / "user-test.html").write_text(template.replace("__QUESTIONS__", data), encoding="utf-8")
    copyfile(ROOT / "docs/defense.html", out / "defense.html")
    copyfile(ROOT / "汇报材料/ResearchTrail_模拟答辩.pdf", out / "defense.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "frontend/.cache/course/assets")
    build(parser.parse_args().out)
