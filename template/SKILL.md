---
name: FILL-skill-name
description: >-
  FILL: what this skill does, in one or two sentences. Then when to use it, in the words the
  user would actually say ("whenever the user asks to ..., drops ... into ... or asks for the
  /FILL workflow, even without saying 'skill'"). End with what it never does.
---

# FILL: Skill title

**Tier:** FILL 1, 2 or 3 (see `STANDARD.md` §2)
**Business rules:** FILL path to the ontology or rulebook this skill uses (tier 2+)

Delete any section your tier does not require. Keep this file under 250 lines: it is the index,
not the manual. Detail goes in `references/` or the rulebook.

## Done when
FILL: one check that could come back "no", e.g. "every file in inbox/ is filed and the
read-back finds each one", or "the ledger shows exactly one row per approved payment".

## Never touch
- FILL: the files, fields and systems this skill must never change (and any a human owns).
- Never sends. Anything that cannot be undone waits for a human's go.

## Sources
Read only the sections this job needs, never whole files:
- FILL: e.g. `python3 tools/read_section.py rulebook/ORDERS.md "Order states"`

## Steps
1. FILL: gather. Scripts return evidence, not conclusions.
2. FILL: work out the changes.
3. Show every change as one table (the dry run). Wait for the go.
4. Apply with `--apply`. The script checks "already there?" before each write.
5. Run the checks below, then the end report.

## Checks
- **Outcome check:** FILL. It compares the result against something this skill did not
  produce (a read-back, the system of record, the sent-mail folder).
- **Golden cases:** `checks/golden.json`. Run `python3 checks/run_golden.py` before and after
  any change to this skill or its scripts.
- **Bug log:** FILL: `bugs.md`, or the business's own bug log.

## Progress
- **Progress:** FILL: `PROGRESS.md`, or the named store (a database view, a register, a run log).
- **Writes:** FILL: every file or field this skill writes. It must be the only writer of each.

## Stop when
(Tier 3.)
- The same error comes back twice → stop, write it to PROGRESS.md, ask a human.
- FILL: the budget, e.g. more than 30 files or more than 20 minutes.
- Anything contradicts its source → stop and show the evidence.

## End report
Always these three headings, in this order:
- **Done:** what was finished, with counts.
- **Not done:** what was held, and why.
- **Needs you:** each decision a human has to make, one line each.
