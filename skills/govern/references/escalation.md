# When to stop and ask

build-unit and audit both meet decisions the record does not make. This file
is the one policy they follow; each skill hands the point to govern ("Point
(one open decision)"), which records it and builds its check.

**The test.** Picture the choice shipped and in use for a month, and then the
owner says it was wrong. Would one later commit to this repo, no larger than the
one that made it, put everything right?

- **No, or you cannot tell** → stop and ask now. Something would remain that
  the commit does not take back: for people, for what is stored, for anyone
  who came to rely on it, or in the units that copied it by then.
- **Yes** → keep going, as below.

Judge the consequence, not the topic. There is deliberately no list of topics
here: a list gets read as complete, so what nobody thought of passes as safe,
and a trivial edit in a listed area stops for nothing. Say in one line what
would remain, or why nothing would.

**Keep going.** Take the narrowest local choice (a plain error inside the
unit, no new shared type), mark it with a comment naming the missing decision,
and list it in the report. It is your choice, not the owner's: wherever it is
written down it says `proposed` until they answer. The questions are then
asked together once the work is done, so the owner is interrupted once per
task, not once per point. In a project set up small this is the normal way
decisions get made, not a failure.

**When the owner cannot be asked**, write each question to `QUESTIONS.md`
with at least two options, their costs and a recommendation, mark what is
written `proposed`, and continue on the recommendation. Never leave the choice
silent, and never mark it decided: only the owner accepts a decision.

A rule that points to a file that does not exist is
reported as broken, not guessed around. If an edit to the record is refused
by a guard (CODEOWNERS, the `PreToolUse` hook), put the same text in a
`decision` issue for the owner to apply; never turn the guard off to get
through.

The working skill keeps its own boundary: it never edits `docs/adr/`,
`AGENTS.md`, `CLAUDE.md` or the checks, with one exception: the Read first
line for a skill the owner just accepted (`sources.md`). The record changes in
govern, and the work that asked uses the answer at once.
