# PLAN — <job> <date>

Tier 3 only, and only when the job is long enough to split (STANDARD.md §5). Delete otherwise.
Written by the planner (smarter model). The executor (cheaper model) reads only this file and
the files it names, follows it exactly and never changes it.

**Scope:** <path to SKILL.md> → *Done when*: <copy the one line>

## Steps
| # | Action (prefer a script) | Expect | Check |
|---|---|---|---|
| 1 | `python3 scripts/<script>.py <file>` | <what the output should look like> | <a check that could fail> |
| 2 | <next> | | |

## Stop and return to the planner if
- a field is missing or a value contradicts its source
- the same error comes back twice
- anything is not covered by a step above

## Never
- write without `--apply`, and never run `--apply` — the planner proposes and a human approves
- send anything

## Report back
**Done:** … **Not done (why):** … **Questions:** …
