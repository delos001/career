"""
check_split.py - check each split run against its input, and compare the two Claude runs.

Per run and application:
  - origin: a statement word that is not in its unit (after light stemming) and is not one of
    the allowed linking words;
  - coverage: a content word of the unit that appears in none of its statements;
  - missing units: a unit with no statement.
Repeatability (claude_r1 vs claude_r2): per unit, whether the two runs give the same set of
statements (normalized: lowercase, punctuation stripped), plus the share of statements shared.

Writes check_split.md.

Usage:
    python check_split.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPS = ["APP-029", "APP-026", "APP-028"]
RUNS = ["claude_r1", "claude_r2", "densex"]

# Words the split prompt lets a statement add (densex is held to the same list for comparison)
ALLOWED = {"the", "role", "is", "are", "has", "requires", "require", "a", "an",
           # the prompt's own example wording for example lists ("The languages include SAS")
           "include", "includes"}

# Function words: never required for coverage
STOP = set("""a an the and or of to in on for with by as at from into within across
this that these those is are be been being will can may should must which who whom whose
its it their our your we you they our such including e.g. eg etc not but also well both
other any all each per via than then so including e g while them it""".split())


def words(text):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower().replace("’", "'"))


IRREGULAR = {"led": "lead"}


def stem(w):
    """Light stem so verb and plural forms match (define/defines/defined, span/spanning)."""
    w = IRREGULAR.get(w, w)
    w = re.sub(r"'s$", "", w)
    for suf in ("ings", "ing", "ies", "ied", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
            break
    w = re.sub(r"e$", "", w) if len(w) > 3 else w      # define -> defin, defines -> defin
    w = re.sub(r"([b-df-hj-np-tv-z])\1$", r"\1", w)    # spann -> span
    return w


def read_input(app):
    units = {}
    for line in (HERE / "input" / f"{app}.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^- (S-\S+): (.*)$", line)
        if m:
            units[m.group(1)] = m.group(2)
    return units


def read_split(run, app):
    path = HERE / "split" / run / f"{app}.md"
    if not path.exists():
        return None
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(S-[^|\s]+)\s*\|\s*(.*?)\s*\|\s*$", line)
        if m:
            out.setdefault(m.group(1), []).append(m.group(2))
    return out


def norm(s):
    return " ".join(words(s))


def main():
    out = ["# Split checks", ""]
    for app in APPS:
        units = read_input(app)
        out += [f"## {app} ({len(units)} units)", "",
                "| Run | Statements | Units missing | Units with outside words | Units with dropped words |",
                "|---|---|---|---|---|"]
        detail = []
        splits = {}
        for run in RUNS:
            sp = read_split(run, app)
            splits[run] = sp
            if sp is None:
                out.append(f"| {run} | not run | | | |")
                continue
            n_st = sum(len(v) for v in sp.values())
            missing = [u for u in units if u not in sp]
            origin_units, cover_units = 0, 0
            for uid, text in units.items():
                if uid not in sp:
                    continue
                src = {stem(w) for w in words(text)}
                outside = sorted({w for s in sp[uid] for w in words(s)
                                  if stem(w) not in src and w not in ALLOWED})
                said = {stem(w) for s in sp[uid] for w in words(s)}
                dropped = sorted({w for w in words(text) if w not in STOP and stem(w) not in said})
                if outside:
                    origin_units += 1
                    detail.append(f"- {run} {uid} outside: {', '.join(outside)}")
                if dropped:
                    cover_units += 1
                    detail.append(f"- {run} {uid} dropped: {', '.join(dropped)}")
            out.append(f"| {run} | {n_st} | {len(missing)} | {origin_units} | {cover_units} |")
        a, b = splits.get("claude_r1"), splits.get("claude_r2")
        if a and b:
            same, shared, total = 0, 0, 0
            for uid in units:
                sa = {norm(s) for s in a.get(uid, [])}
                sb = {norm(s) for s in b.get(uid, [])}
                same += sa == sb
                shared += len(sa & sb)
                total += len(sa | sb)
            # by fact: a statement's content-word stems (linking words and "the role" ignored)
            # the subject the run chose ("The role" / "This individual" / "The leader") is not a fact
            subj = {"individual", "leader", "incumbent", "director", "role"}

            def fact(s):
                return frozenset(stem(w) for w in words(s)
                                 if w not in STOP and w not in ALLOWED and w not in subj)
            f_same, f_shared, f_total = 0, 0, 0
            for uid in units:
                fa = {fact(s) for s in a.get(uid, [])}
                fb = {fact(s) for s in b.get(uid, [])}
                f_same += fa == fb
                f_shared += len(fa & fb)
                f_total += len(fa | fb)
            out += ["", f"Repeatability (claude_r1 vs claude_r2), exact wording: {same} of {len(units)} "
                    f"units identical; {shared} of {total} statements in both runs ({shared / total:.0%}).",
                    f"Repeatability by fact (same content words): {f_same} of {len(units)} units "
                    f"identical; {f_shared} of {f_total} facts in both runs ({f_shared / f_total:.0%})."]
        out += ["", "<details><summary>Flagged units</summary>", ""] + detail + ["", "</details>", ""]
    (HERE / "check_split.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(l for l in out if not l.startswith("- ")))


if __name__ == "__main__":
    main()
