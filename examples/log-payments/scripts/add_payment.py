#!/usr/bin/env python3
"""Add one payment to the ledger (ledger.csv), keyed by payment ID. The only writer of the ledger.

    add_payment.py --store <file.csv> --id <ID> --value <amount>            # dry run
    add_payment.py --store <file.csv> --id <ID> --value <amount> --apply    # write

It shows the five habits every script follows (STANDARD.md §3-§4):
  1. One job, small output: prints one JSON object, nothing else.
  2. Dry run by default: without --apply it only says what it WOULD do.
  3. Safe to run twice: an ID already in the store is reported "already there", never re-added.
  4. Errors carry the fix: every failure says what is wrong and what to do.
  5. Outcome check: after writing, it reads the file back and confirms the row is there.

Exit codes: 0 ok · 1 refused (bad input or check failed — read "fix") · 2 file problem.
"""
import argparse, csv, json, os, sys

FIELDS = ["id", "value"]


def out(result, code=0):
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(code)


def read_store(path):
    if not os.path.exists(path):
        out({"action": "error", "error": f"store not found: {path}",
             "fix": "check the --store path, or create the file with the header line id,value"}, 2)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            out({"action": "error", "error": f"unexpected columns {reader.fieldnames}",
                 "fix": f"the first line of {path} must be: {','.join(FIELDS)}"}, 2)
        return list(reader)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--store", required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--apply", action="store_true", help="write; without it, dry run only")
    a = p.parse_args()

    try:
        value = float(a.value)
    except ValueError:
        out({"action": "error", "error": f"value is not a number: {a.value!r}",
             "fix": "pass the amount as digits only, e.g. --value 1250.00"}, 1)

    rows = read_store(a.store)

    # Safe to run twice: look before writing.
    same_id = [r for r in rows if r["id"] == a.id]
    if same_id:
        existing = same_id[0]["value"]
        if float(existing) == value:
            out({"action": "already there", "id": a.id, "value": existing})
        # Evidence, not a conclusion: show both values and stop; a human decides.
        out({"action": "blocked", "id": a.id, "in_store": existing, "given": a.value,
             "fix": "the ID exists with a different value: a human decides which is right"}, 1)

    if not a.apply:
        out({"action": "add", "id": a.id, "value": a.value, "applied": False})

    with open(a.store, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow({"id": a.id, "value": a.value})

    # Outcome check: read back from the file, not from memory of what we wrote.
    if not any(r["id"] == a.id for r in read_store(a.store)):
        out({"action": "error", "error": "row not found after writing",
             "fix": "check the file is not open in Excel, then rerun"}, 1)
    out({"action": "add", "id": a.id, "value": a.value, "applied": True, "checked": True})


if __name__ == "__main__":
    main()
