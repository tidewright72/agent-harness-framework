# The standard

Every agent (Claude Code skill) built with this framework follows this page. v1, December 2026.

**How to use it**
- **New agent:** copy `template/` to `~/.claude/skills/<name>/`, fill in every `FILL`, then run
  `python3 check_agent.py ~/.claude/skills/<name>` until it passes.
- **Existing agents:** run `python3 check_agent.py --all ~/.claude/skills` to see the gaps. Fix
  a gap when it causes a real failure; don't retrofit everything at once.
- **Business rules** (what an order, a customer, a payment *is*) never live here or in a skill.
  They live in your business's rulebook, indexed by an ontology file (`ontology/_TEMPLATE.md`;
  filled-in example: `examples/online-shop-ontology.md`).

---

## 1. The idea in four lines
- The **model** reasons and proposes. The **harness** is everything else: what the agent sees,
  touches and remembers, what counts as done and when it must stop.
- When an agent fails, fix the harness first: a better model given the same gaps makes the same mistake.
- **Instructions get skipped; checks don't.** Turn every important sentence into a check,
  a script or a permission. Keep the sentence only to explain *why*.
- Add a part only when a real failure pays for it.

## 2. Three tiers: build only what the job needs
| Tier | When | Must have |
|---|---|---|
| **1 Helper** | One-off or short, a human watching | Scope (*Done when*, *Never touch*) · End report |
| **2 Workflow** | A repeated job | + Sources · Scripts · Progress · Proof with golden cases |
| **3 Unattended / high stakes** | Runs with nobody watching, or touches money, customers or the system of record | + Limits (*Stop when*) · Lessons (a bug log) · review after 30 runs · model split if the job is long |

## 3. Three moments, eight parts
Every run has a before, a during and an after. A reliable agent has parts guarding each moment.

| Moment | Part | Answers | Lives in |
|---|---|---|---|
| **Before:** know the job and the world | **Scope** | What is the job, what is off-limits, and how will we know it is finished? | `SKILL.md` → *Done when*, *Never touch* |
| | **Sources** | Which file is the truth for each thing, and which rule applies? | `SKILL.md` → *Sources*: named sections of the ontology and rulebook, never whole files (`tools/read_section.py`) |
| **During:** act without doing harm | **Scripts** | How does it act? | `scripts/`: one job each, dry run by default, safe to run twice, small output, loud failures |
| | **Gates** | What needs a human's go? | `--apply` flags the scripts enforce, plus permission settings (`~/.claude/settings.json`). A sentence in `SKILL.md` is not a gate |
| | **Limits** | When does it give up and ask? | `SKILL.md` → *Stop when* |
| **After:** prove it and remember | **Proof** | Is it really done? | `SKILL.md` → *Checks*: an outcome check, plus golden cases in `checks/` |
| | **Progress** | Where did it get to, and what did it write? | `SKILL.md` → *Progress*: `PROGRESS.md` or a named store (a database view, a register, a run log) |
| | **Lessons** | What broke, and what stops it coming back? | The bug log: each entry ends in a new check, rule, script or gate |

**"Done when" is the most important line.** It must be something that could come back "no":
a script's exit code, a read-back, a count that must match. "Looks right" is not done.

## 4. Rules every agent keeps
1. **Nothing goes out without a human.** Emails and messages are drafts; a person presses Send.
2. **Propose, then apply.** Every write has a dry run that shows the exact change. Nothing is
   written until a human says go. The gate is a flag (`--apply`) the script enforces, not a sentence.
3. **Never guess.** Unclear → stop and show the evidence. A blank beats a wrong value.
   A script returns *evidence* (every candidate it found, and where), never a conclusion it guessed.
4. **Safe to run twice.** Every write first checks "is this already there?". Running again with
   the same input creates nothing new: no double invoice, no duplicate row.
5. **One writer per source of truth.** Each file, field or record has exactly one script that
   writes it. Everything else reads it, or asks that script.
6. **Golden tests decide whether a change goes in.** Run them before and after any change to a
   skill or script. An old case breaking blocks the change.
7. **Errors carry the fix.** Say what was missing and where to find it, never a bare "failed".
8. **The doer never judges its own work.** The outcome check compares against something the
   agent did not produce itself: a read-back, the system of record, the sent-mail folder.
9. **A fixed end report: Done / Not done (why) / Needs you.** Readable in 10 seconds, and a
   fresh session can continue from it.
10. **Use the least intelligent mechanism that works:** lookup → script → cheaper model → smarter model.
11. **Remove as much as you add** (tests excepted), unless the fix is for a fault that costs money or a customer.

## 5. Model split: smart planner, cheap executor (tier 3, long jobs only)
| Work | Who | Examples |
|---|---|---|
| Same answer every time | **A script, no model** | copy, rename, calculate, match IDs |
| Bounded reading or filling | **A cheaper model** (a subagent set to a cheaper model) | pull fields from a PDF, fill a template, sort into known categories |
| Judgement | **A smarter model** (the main session) | what the customer wants, the plan, anything new, the final review |

- The planner writes `PLAN.md` (see `template/PLAN.md`). The executor reads **only** the plan
  and the files it names (never the conversation) and never changes the plan.
- Every step names its check. A step that can't be checked isn't ready for a cheaper model.
- On anything unexpected the executor **returns, never guesses**.
- Anything that can't be undone: the planner proposes and a human approves. Never the executor.
- Prove the cheaper model on the golden cases first. A step it often fails moves up a level
  or becomes a script. For short jobs don't split: the handoff costs more than it saves.

## 6. File lifecycle: the project lives in files, not in a chat
| File | Rule | Size |
|---|---|---|
| `PROGRESS.md` | **Rewrite**, don't append. Finished items shrink to one line, then drop off | ≤ 100 lines |
| `log/YYYY-MM.md` | One dated line per finished step; a new file each month. Not read at the start | grows, unread |
| Rules / ontology | A decision that proves permanent **moves here and leaves PROGRESS** | one line per real lesson |
| `SKILL.md` | The index, not the manual. Detail goes to `references/` or the rulebook | ≤ 250 lines (hard stop 400) |
| Business records | Data. Scripts query them; the agent never reads them whole | any size |

- Update at **checkpoints**: after each finished step, before anything risky, before the session ends.
- A fresh session must be able to continue from the files alone.
- **Keep each project folder under git** so files can be rewritten freely: the history is in git.
- `check_agent.py` enforces the size limits.

## 7. One home for every rule
- **General rules** (how agents are built) → this page.
- **Business rules** (what things mean) → the business's rulebook, indexed by its ontology file.
- **A skill** holds only its own steps and edge cases. A rule that two skills need goes to the rulebook.
- **Claude's memory** holds pointers and preferences, not business rules. A rule found only in
  memory moves to its rulebook, and the memory note becomes a pointer.
- Changing a rule: search for the phrases the old one owned, everywhere, before calling it done.

## 8. When a run fails: find the moment, then fix the part
Ask where it went wrong: **before** (it misread the job or the data), **during** (it did
something it should not have) or **after** (it could not prove or remember what it did).
Correct the run by hand if you must, but the bug is closed only when a part changes.

| What you saw | Moment | Part to fix |
|---|---|---|
| Did more, or less, than the job | Before | **Scope**: sharpen *Done when* and *Never touch* |
| Used an old copy instead of the real source | Before | **Sources**: name where the truth lives in the ontology |
| Moved something on too early ("the customer says they paid") | Before | **Sources**: add the evidence rule under *What moves a thing forward* |
| Filled a blank with a guess | During | **Scripts**: return every candidate as evidence; a blank beats a wrong value |
| Created a duplicate when run again | During | **Scripts**: check "already there?" before each write |
| Two agents overwrote each other | During | **Scripts**: one writer per source of truth |
| Changed or sent something without a go | During | **Gates**: an `--apply` flag or a removed permission, not a firmer sentence |
| Kept retrying the same error | During | **Limits**: *Stop when*, and who to ask |
| Said "done" but it was not | After | **Proof**: check against something the agent did not produce |
| The next session redid work or lost a decision | After | **Progress**: write it to `PROGRESS.md` at each checkpoint |
| A fixed bug came back | After | **Lessons**: the fix was not a check; add a golden case |

## 9. Changing this standard
Only when a real failure or a repeated pattern pays for it. One line per change below.

**Changes**
- 2026-12 — v1, distilled from a working set of production skills that run a small business's
  daily admin.
