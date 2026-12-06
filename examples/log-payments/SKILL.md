---
name: log-payments
description: >-
  Adds payments from the payment provider's CSV export to the shop's ledger, one row per
  payment ID. Use whenever the user drops a payments export into inbox/, or asks to log,
  import or record payments, even without saying "skill". Proposes every new row first.
  Never edits or deletes an existing row, never issues refunds and never sends anything.
---

# Log payments

A filled-in example of `template/SKILL.md` (tier 2). It passes `check_agent.py`.

**Tier:** 2
**Business rules:** `../online-shop-ontology.md` → *Payment*, *Ledger*

## Done when
Every payment ID in the export is in `ledger.csv` exactly once, and `add_payment.py` read
each new row back after writing it (every `--apply` call printed `"checked": true`).

## Never touch
- An existing ledger row. A payment ID already there with a different amount is shown as
  `blocked`, never overwritten.
- Orders, refunds and the payment provider itself.
- Never sends anything.

## Sources
- `../online-shop-ontology.md`: the *Payment* and *Ledger* rows only.

## Steps
1. For each row in the export, run `python3 scripts/add_payment.py --store ledger.csv --id <payment id> --value <amount>`
   (no `--apply`). It answers `add`, `already there` or `blocked`.
2. Show one table: every `add` and every `blocked` with both amounts. Wait for the go.
3. Run the approved `add` rows again with `--apply`.
4. Run the checks, then the end report.

## Checks
- **Outcome check:** `add_payment.py` reads the ledger back after each write and exits 1 if
  the row is not there.
- **Golden cases:** `checks/golden.json`. Run `python3 checks/run_golden.py` before and after
  any change.
- **Bug log:** `bugs.md`.

## Progress
- **Progress:** `ledger.csv` itself. A rerun skips every ID already there, so an interrupted
  run is simply run again.
- **Writes:** `ledger.csv` only. This skill is its only writer.

## End report
- **Done:** rows added (count), rows already there (count).
- **Not done:** rows blocked, each with both amounts.
- **Needs you:** which amount is right for each blocked row.
