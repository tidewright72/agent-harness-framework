#!/usr/bin/env python3
"""Audit a skill folder against STANDARD.md. Reads files only; never runs or changes anything.

    python3 check_agent.py <skill folder>          # full report for one skill
    python3 check_agent.py --all <skills folder>   # one line per skill

FAIL = the standard is not met (each comes with its fix). WARN = a heuristic worth a look.
ASK  = what no file check can prove; answer it yourself.

Exit 0 no FAIL · 1 at least one FAIL · 2 folder or SKILL.md missing.
"""
import json, os, re, sys

SKILL_WARN, SKILL_MAX = 250, 400   # SKILL.md lines (STANDARD.md §6)
PROGRESS_MAX = 100                 # PROGRESS.md lines
LOG_WARN = 500                     # lines in one monthly log

TIER_RE = re.compile(r"\*\*Tier:\*\*\s*([123])\b")
WRITE_HINTS = re.compile(r"\.save\(|open\([^)]*['\"][wa]b?['\"]|write_text\(|shutil\.(move|copy)|"
                         r"os\.(rename|replace|remove)|\.writerow|requests\.(post|patch|put|delete)|"
                         r"httpx\.(post|patch|put|delete)")
LOUD_HINTS = re.compile(r"(sys\.exit|SystemExit|\bexit)\(\s*(?!0\s*\)|\))|raise \w+")

REQUIRED = {  # section heading -> lowest tier that needs it
    "Done when": 1, "Never touch": 1, "End report": 1,
    "Sources": 2, "Checks": 2, "Progress": 2,
    "Stop when": 3,
}
FIXES = {
    "Done when": "add '## Done when' with one check that could come back \"no\"",
    "Never touch": "add '## Never touch' listing what this skill must never change",
    "End report": "add '## End report' with Done / Not done / Needs you",
    "Sources": "add '## Sources' naming the ontology/rulebook sections it reads (never whole files)",
    "Checks": "add '## Checks': outcome check, golden cases, bug log",
    "Progress": "add '## Progress': where progress lives, and every file/field it writes",
    "Stop when": "add '## Stop when': same error twice, a budget, contradicting evidence",
}


def sections(text):
    """heading text (lower) -> body, for level-2 headings."""
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            cur = re.sub(r"[`*_]", "", m.group(1)).strip().lower()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def find_section(secs, name):
    name = name.lower()
    for k, v in secs.items():
        if k.startswith(name):
            return v
    return None


def has_golden(folder):
    g = os.path.join(folder, "checks", "golden.json")
    if os.path.exists(g):
        try:
            with open(g, encoding="utf-8") as f:
                return len(json.load(f)) > 0
        except (OSError, json.JSONDecodeError):
            return False
    # Older layouts already in use: tests/ folder, scripts/test_*.py, scripts/golden.json
    if os.path.isdir(os.path.join(folder, "tests")) and os.listdir(os.path.join(folder, "tests")):
        return True
    sd = os.path.join(folder, "scripts")
    if os.path.isdir(sd):
        return any(n.startswith("test_") or n == "golden.json" for n in os.listdir(sd))
    return False


def line_count(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f)


def audit(folder):
    """Returns (tier, fails, warns, asks). tier None = no Tier line."""
    fails, warns, asks = [], [], []
    skill_md = os.path.join(folder, "SKILL.md")
    with open(skill_md, encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Frontmatter
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not fm:
        fails.append("no frontmatter → start SKILL.md with --- name: / description: ---")
    else:
        if not re.search(r"^name:\s*\S", fm.group(1), re.M):
            fails.append("frontmatter has no name → add 'name: <skill-name>'")
        if not re.search(r"^description:", fm.group(1), re.M):
            fails.append("frontmatter has no description → add when to use it, in the user's words")

    left = len(re.findall(r"\bFILL\b", text))
    if left:
        fails.append(f"{left} FILL marker(s) still in SKILL.md → fill them in or delete the line")

    m = TIER_RE.search(text)
    tier = int(m.group(1)) if m else None
    if tier is None:
        fails.append("no tier → add a line '**Tier:** 1', '2' or '3' (STANDARD.md §2)")
        check_tier = 1
    else:
        check_tier = tier

    secs = sections(text)
    for name, need in REQUIRED.items():
        if check_tier >= need:
            body = find_section(secs, name)
            if body is None:
                fails.append(f"missing section '{name}' → {FIXES[name]}")
            elif not body:
                fails.append(f"section '{name}' is empty → {FIXES[name]}")

    done = find_section(secs, "Done when")
    if done and re.search(r"\b(looks? (right|good|ok)|should (work|pass))\b", done, re.I):
        warns.append("'Done when' reads like an impression → make it a check that could say no")

    end = find_section(secs, "End report")
    if end is not None and end:
        for word in ("Done", "Not done", "Needs you"):
            if word.lower() not in end.lower():
                fails.append(f"End report lacks '{word}' → use Done / Not done / Needs you")

    if check_tier >= 2:
        prog_sec = find_section(secs, "Progress") or ""
        if prog_sec and "writes" not in prog_sec.lower():
            warns.append("Progress does not list what it writes → name every file/field (one writer each)")
        if not has_golden(folder):
            fails.append("no golden cases → add checks/golden.json with at least one real, checked case")

    # Size limits
    n = len(text.splitlines())
    if n > SKILL_MAX:
        fails.append(f"SKILL.md is {n} lines (limit {SKILL_MAX}) → move detail to references/ or the rulebook")
    elif n > SKILL_WARN:
        warns.append(f"SKILL.md is {n} lines (aim ≤ {SKILL_WARN}) → it should be an index, not a manual")

    prog = os.path.join(folder, "PROGRESS.md")
    if os.path.exists(prog) and line_count(prog) > PROGRESS_MAX:
        fails.append(f"PROGRESS.md is {line_count(prog)} lines (limit {PROGRESS_MAX}) → rewrite it; "
                     "history to log/, lessons to the rules")

    logd = os.path.join(folder, "log")
    if os.path.isdir(logd):
        for name in sorted(os.listdir(logd)):
            p = os.path.join(logd, name)
            if not re.fullmatch(r"\d{4}-\d{2}\.md", name):
                warns.append(f"log/{name} is not named YYYY-MM.md → one file per month")
            elif line_count(p) > LOG_WARN:
                warns.append(f"log/{name} is {line_count(p)} lines → too much detail per step?")

    # Scripts (heuristics — WARN only)
    sd = os.path.join(folder, "scripts")
    scripts = []
    if os.path.isdir(sd):
        scripts = [n for n in sorted(os.listdir(sd))
                   if n.endswith(".py") and not n.startswith("test_")]
    if check_tier >= 2 and not scripts:
        warns.append("no scripts/ → fine for pure judgement work; otherwise move repeat steps into a script")
    for n in scripts:
        with open(os.path.join(sd, n), encoding="utf-8", errors="replace") as f:
            src = f.read()
        if not re.match(r'\s*(#![^\n]*\n)?\s*("""|\'\'\')', src):
            warns.append(f"scripts/{n}: no docstring at the top → one-line summary: what it does, exit codes")
        if not LOUD_HINTS.search(src):
            warns.append(f"scripts/{n}: no non-zero exit found → it may fail silently")
        if WRITE_HINTS.search(src) and "--apply" not in src:
            warns.append(f"scripts/{n}: seems to write but has no --apply → dry run by default")

    if check_tier >= 2:
        asks.append("Safe to run twice? Run it twice on the same input: nothing new on the second run?")
        asks.append("Is this skill the only writer of every file/field under Progress → Writes?")
    if check_tier >= 3:
        asks.append("Does the outcome check compare against something the skill did not produce itself?")
    return tier, fails, warns, asks


def one(folder):
    if not os.path.isfile(os.path.join(folder, "SKILL.md")):
        print(f"ERROR no SKILL.md in {folder}\nfix: point at a skill folder (the one holding SKILL.md)")
        return 2
    tier, fails, warns, asks = audit(folder)
    print(f"{os.path.basename(os.path.normpath(folder))} — tier {tier or '?'}\n")
    for x in fails:
        print(f"FAIL  {x}")
    for x in warns:
        print(f"WARN  {x}")
    for x in asks:
        print(f"ASK   {x}")
    print(f"\n{'PASS' if not fails else 'NOT YET'}: {len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


def many(root):
    if not os.path.isdir(root):
        print(f"ERROR not a folder: {root}")
        return 2
    rows, worst = [], 0
    for name in sorted(os.listdir(root)):
        folder = os.path.join(root, name)
        if not os.path.isfile(os.path.join(folder, "SKILL.md")):
            continue
        tier, fails, warns, _ = audit(folder)
        if tier is None:
            status = "not on standard (no Tier line)"
        else:
            status = "PASS" if not fails else f"{len(fails)} fail"
            worst = max(worst, 1 if fails else 0)
        rows.append((name, tier or "-", status, len(warns)))
    w = max((len(r[0]) for r in rows), default=10)
    print(f"{'skill'.ljust(w)}  tier  status{' ' * 26}warn")
    for name, tier, status, nw in rows:
        print(f"{name.ljust(w)}  {str(tier).ljust(4)}  {status.ljust(32)}{nw}")
    print("\nDetail for one skill: python3 check_agent.py <folder>")
    return worst


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--all":
        sys.exit(many(args[1]))
    if len(args) == 1 and not args[0].startswith("-"):
        sys.exit(one(args[0]))
    print(__doc__)
    sys.exit(2)
