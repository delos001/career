"""
make_inputs.py - write the kept units of the test applications as input files.

For each application, reads <app>/scratch/jd_sentences.md with the repo's reader, keeps
units the jd-marker did not move out, and writes temp/onet_probe/input/<APP>.md:
one '- <Unit ID>: <text>' line per unit, under its heading.

Usage:
    python make_inputs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\delos\code\career\scripts")
import jd_sentences  # noqa: E402

APPS = {
    "APP-029": "bi_APP-029_2026-11",
    "APP-026": "otsuka_APP-026_2026-10",
    "APP-028": "jazz_APP-028_2026-11",
}
ROOT = Path(r"C:\Users\delos\code\career\personal\applications")
OUT = Path(__file__).resolve().parent / "input"
OUT.mkdir(exist_ok=True)

for app, folder in APPS.items():
    units = jd_sentences.read((ROOT / folder / "scratch" / "jd_sentences.md").read_text(encoding="utf-8"))
    lines, heading = [f"# {app}", ""], None
    kept = [u for u in units if not u["mark"]]
    for u in kept:
        if u["heading"] != heading:
            heading = u["heading"]
            lines += ["", f"## {heading or '(no heading)'}", ""]
        lines.append(f"- {u['id']}: {u['text']}")
    (OUT / f"{app}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(app, len(kept), "units")
