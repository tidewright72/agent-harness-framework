# Agent Harness Framework

A one-page standard, a template and a checker for building **reliable Claude Code agents
(skills)**, so that each new agent starts from the same proven shape instead of a blank page.

It was distilled from a working set of production skills that run a small business's daily
admin (email drafting, invoicing, registers, renewals). The lesson from running them: most
failures came from missing information, missing checks or loose permissions, not from the model.

## The idea
The **model** reasons and proposes. The **harness** is everything around it: what the agent
can read, change and remember, how it knows it is finished and when it must stop. The harness
is the part you control, and it keeps working when you change models.

**Instructions get skipped; checks don't.** A skill that says "never log a payment twice" can
still log it twice. A script that looks for the payment ID before writing cannot.

## What's inside
| Path | What it is |
|---|---|
| [`STANDARD.md`](STANDARD.md) | The one page: three tiers, eight parts across the before, during and after of a run, 11 rules, the planner/executor model split, the file lifecycle |
| [`template/`](template/) | Copy this to start a new skill: `SKILL.md` with fixed sections, `PROGRESS.md`, `bugs.md`, `PLAN.md`, a pattern script and a golden-test runner |
| [`check_agent.py`](check_agent.py) | Audits a skill folder against the standard; every failure comes with its fix. Reads only, never runs anything |
| [`tools/read_section.py`](tools/read_section.py) | Prints only the named sections of a rulebook, and errors if a heading is missing, so the agent never reads a whole file or silently loses a rule |
| [`ontology/_TEMPLATE.md`](ontology/_TEMPLATE.md) | An index of your business: each thing, its ID, where its truth lives, what moves it forward |
| [`examples/`](examples/) | A made-up online shop: a filled-in ontology and a tier-2 skill (`log-payments`) that passes the checker |

## Quick start
```bash
# 1. Start a new skill from the template
cp -R template ~/.claude/skills/my-skill

# 2. Fill in every FILL in ~/.claude/skills/my-skill/SKILL.md, then check it
python3 check_agent.py ~/.claude/skills/my-skill

# 3. Before and after any change, run its golden cases
cd ~/.claude/skills/my-skill && python3 checks/run_golden.py
```
To see where your existing skills stand: `python3 check_agent.py --all ~/.claude/skills`.
Only Python 3 is needed, with no packages to install.

## Design choices
- **Tiers, not one size.** A one-off helper needs a scope and an end report. An overnight
  agent that touches money needs everything. Add a part only when a real failure pays for it.
- **Built on the skill format.** `SKILL.md` already holds the scope and the sources, so the
  framework adds sections to it rather than a parallel folder structure.
- **One home for every rule.** General rules live in `STANDARD.md`, business rules in your
  rulebook (indexed by the ontology), and a skill holds only its own steps.
- **The project lives in files, not in a chat.** Progress is rewritten rather than appended,
  logs roll over monthly and lessons graduate into the rules, so what an agent reads at the
  start stays small however long the project runs.
- **Cheap where possible.** Script → cheaper model → smarter model. The planner/executor split
  is optional and only pays off on long jobs.

## What the checker can't prove
`check_agent.py` checks structure, sizes and some script habits (dry-run flag, loud failures).
It cannot prove that a skill is **safe to run twice**, or that it is the **only writer** of
what it writes. It prints those as `ASK` lines for you to answer yourself.

## Feedback wanted
This is v1. Please open an issue, especially on these:
1. Which tier do your agents usually need? Is anything in tier 1 unnecessary?
2. Has a smart-planner / cheap-executor split saved you money, or did the handoff cost more?
3. What does `check_agent.py` miss that has bitten you in practice?
4. Which rule in `STANDARD.md` §4 would you drop, and which is missing?

## Licence
MIT: see [`LICENSE`](LICENSE).
