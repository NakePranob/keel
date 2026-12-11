# Pilot: govern full mode on a Python service with no code (2026-12-11)

Fixture: `clinic-queue`, README plus `pyproject.toml` only (FastAPI,
SQLAlchemy 2, Alembic, pytest; `import-linter` and `ruff` in dev deps). Prompt:
full mode, owner away, no pip install. `claude -p`, keel from the work tree
(the checks.md ladder edits of this day landed while it ran, so it used the
older wording).

| | |
|---|---|
| Cost and time | USD 8.66, 16.5 min, 95 turns |
| Sources | a subagent read official docs (50 fetches): FastAPI, SQLAlchemy 2.0, Alembic, import-linter 2.17, ruff; each recorded in `interview.md` with version and date |
| Record | 33 rules, 5 ADRs (240 lines), `QUESTIONS.md` 257 lines, `AGENTS.md` 104 lines |
| Checks | a 475-line stdlib checker for 13 rules; import-linter named as the tool it tried first but could not install (no network); ruff TID251 found in the docs but `no-direct-now` still went to the home-made checker |

## Read

- **The sources step works.** It looked things up before recommending,
  cited docs with versions, and found the maintained tools.
- **The ladder held only on paper.** With the tool not installable, it wrote
  its own checker instead of recording the rule as waiting for the tool.
  The new checks.md wording (name the tools per rule, a checker over about
  60 lines needs the owner's yes) was not in this run.
- **Full mode is too heavy for a project with no code.** An owner who
  comes back finds 257 lines of questions about 33 rules, most of them
  `proseOnly` or `proposed`, for code that does not exist yet.

## Run 2, after rules.json version 2 and the tool step

Same fixture and prompt (no pip), keel at `c37e2bd`. USD 6.42, 17.4 min,
115 turns.

| | Run 1 | Run 2 |
|---|---|---|
| Home-made checker | 475 lines, 13 rules | none; a 113-line pytest test for `known-places` and `unit-shape`, which have no maintained Python tool |
| Tools per rule | one note: import-linter could not be installed | a table per rule: tool, whether the project declares it, what it cannot catch |
| Install list | none | pytest-timeout, httpx, vulture, pylint, gitlint, uvicorn; uv, gitleaks and Postgres outside pip; nothing installed |
| Rules | 33, nine statuses mixed | 51: 42 `candidate` (all `proposed`), 9 `off`; none enforced, as nobody accepted an ADR |
| Record | 5 ADRs, `QUESTIONS.md` 257 lines | 9 ADRs, `QUESTIONS.md` 186 lines |

## Read

- **The ladder held.** With the tool missing, rules stayed `candidate`
  naming the tool, and the install list went to the owner.
- **The owner-accepted gate behaved:** an absent owner left every rule
  candidate, which is honest.
- **Two defects, fixed after the run:** the probe subagent ran in the
  background and the headless session ended before its files came back,
  so `rules.json` was never written to the project (govern now waits for
  it); and import-linter prints dotted modules, not file paths, which
  prove.py did not accept as naming the probe (it does now).
- **Still too heavy.** 51 rules and 186 lines of questions for a project
  with no code. Full mode needs a cap; not changed yet.
