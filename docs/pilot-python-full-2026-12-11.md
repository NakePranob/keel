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
