# When to stop and ask

build-unit and audit both meet decisions the record does not make:
the first soft delete, the first money field, the first public route, two
error shapes already in the code. This file is the one policy they follow;
each skill hands the point to govern ("Point (one open decision)"), which
records it and builds its check.

**Stop the work and ask now** only when a wrong guess means tearing work out
later:

- money, prices, rounding, currency;
- deleting or keeping data, and anything a schema change cannot undo;
- permissions, roles, who may see or do what;
- a database schema or migration;
- a public contract: an API shape, a webhook, an error format other systems
  read.

**Otherwise keep going.** Take the narrowest local choice (a plain error
inside the unit, no new shared type), mark it with a comment naming the
missing decision, and list it in the report. The questions are then asked
together once the work is done, so the owner is interrupted once per task,
not once per point. In a project set up small this is the normal way
decisions get made, not a failure.

**When the owner cannot be asked**, write each question to `QUESTIONS.md`
with at least two options, their costs and a recommendation, mark the
decision `proposed` with the question it waits on (a rule stays `candidate`), and continue on the
recommendation. Never leave the choice silent, and never mark it decided:
only the owner accepts a decision.

A rule that points to a file that does not exist (`QUESTIONS.md Q1`) is
reported as broken, not guessed around. If an edit to the record is refused
by a guard (CODEOWNERS, the `PreToolUse` hook), put the same text in a
`decision` issue for the owner to apply; never turn the guard off to get
through.

The working skill keeps its own boundary: it never edits `.conventions/`,
`docs/adr/`, `AGENTS.md` or `CLAUDE.md`. The record changes in govern,
and the work that asked uses the answer at once.
