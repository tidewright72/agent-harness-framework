#!/usr/bin/env python3
"""Run a skill's golden cases. Run it before AND after any change; a failure blocks the change.

    python3 checks/run_golden.py            # from the skill folder

Each case in checks/golden.json:
    {"name": "...", "cmd": ["python3", "scripts/x.py", "..."],
     "expect": {"key": "value"},      # these keys must appear in the JSON printed (others ignored)
     "exit": 0,                       # expected exit code (default 0)
     "confirmed": true}               # answer checked against an independent source

Commands run from the skill folder. A case containing --apply is refused: golden cases
only ever read, so running them can never change anything.

Exit 0 all passed · 1 a case failed · 2 golden.json missing or unreadable.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
GOLDEN = os.path.join(HERE, "golden.json")


def main():
    try:
        with open(GOLDEN, encoding="utf-8") as f:
            cases = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR cannot read {GOLDEN}: {e}\nfix: create it as a JSON list of cases (see this file's docstring)")
        return 2
    if not cases:
        print(f"ERROR {GOLDEN} has no cases\nfix: freeze at least one real case with its checked answer")
        return 2

    failed = 0
    for c in cases:
        name = c.get("name", "?")
        if "--apply" in c["cmd"]:
            print(f"FAIL  {name}: refuses --apply (golden cases must only read)")
            failed += 1
            continue
        r = subprocess.run(c["cmd"], cwd=SKILL, capture_output=True, text=True)
        problems = []
        if r.returncode != c.get("exit", 0):
            problems.append(f"exit {r.returncode}, expected {c.get('exit', 0)}")
        try:
            got = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
        except json.JSONDecodeError:
            got = {}
            problems.append("output was not JSON")
        for k, v in c.get("expect", {}).items():
            if got.get(k) != v:
                problems.append(f"{k}: got {got.get(k)!r}, expected {v!r}")
        tag = " (confirmed case: a real bug)" if c.get("confirmed") else ""
        if problems:
            failed += 1
            print(f"FAIL  {name}{tag}: " + "; ".join(problems))
            if r.stderr.strip():
                print("      stderr: " + r.stderr.strip().splitlines()[-1])
        else:
            print(f"ok    {name}")

    print(f"\n{len(cases) - failed}/{len(cases)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
