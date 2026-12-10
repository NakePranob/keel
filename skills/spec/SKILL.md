---
name: spec
description: >-
  Turn a feature the owner already accepted into one short spec and a set of
  tickets that can each be built and reviewed on their own. Use after grill
  accepts a feature file or govern records a decision, or when the owner
  asks to plan a feature
  before code — "write a spec", "break this into tickets we can build one by
  one", "plan the implementation of X before anyone codes", "what are the
  steps to add X", "break this feature into tickets", "plan the
  implementation", "what are the steps for this feature", "แตก ticket",
  "วางแผนพัฒนา", "ทำ spec ก่อนลงมือ", "แบ่งงานเป็นก้อน". The spec names the
  behaviour, the rules and ADRs it must keep (by rule id), the one seam the
  tests use, what is out of scope, acceptance criteria, and each ticket's
  blocker and whether an agent can finish it alone; the owner confirms the
  cut before it is handed over. Not for deciding what the feature does
  (grill) or how code is built (govern), for building the unit
  (build-unit), or for restructuring code (refactor).
---

# Spec

A decision recorded in an ADR says what should be true. It does not say what
to build first, where the test goes, or when the work is complete. Without
that middle step an agent reads the ADR, guesses, and the review has nothing
to compare the diff with. A spec is that middle step: short, tied to rule
ids, and cut into tickets that each fit one sitting.

This skill does not interview the owner about behaviour. What the feature
does was decided in `grill` (or by an ADR, or a request that states it in
full); how code is built was decided in `govern`. The spec is how those
decisions become work. The one thing it asks is whether the cut into
tickets is right (step 6).

## 1. Read the record

Read the feature file `grill` wrote in `docs/specs/` (it ends at
`<!-- spec continues here -->`; this skill fills the rest of the same file),
`.conventions/rules.json`, every ADR the work touches, `GLOSSARY.md`,
`QUESTIONS.md`, `AGENTS.md`, and the other files in `docs/specs/` so a
second spec does not contradict the first. Read the units the work will
touch.

No feature file → the behaviour must be decided somewhere else: an
accepted ADR, or a request that states who, the rule and the refusal. Then
copy `../grill/references/feature-template.md` and fill its top half from
that source, citing it. When the behaviour is not decided anywhere, stop
and offer the grill skill; a spec written over a guess plans the guess.
A feature file with `Status: proposed` → say so; plan it only on the
owner's word, and carry its open questions into `Assumptions`.

No `.conventions/` → say so. A spec without recorded rules has nothing to
keep, and its tickets cannot cite anything; offer the govern skill
first. If the owner wants the spec anyway, mark every rule reference `none`
and say the record is missing.

## 2. Restate, do not re-ask

Write the problem and the decision in the owner's words, one paragraph each.
Take every fact from the record and the request. Ask only when an answer
changes what gets built and neither the record nor the request holds it —
then ask that one question, not the design tree again. An assumption the
owner has not confirmed goes in the spec under `Assumptions`, never silently
into behaviour.

## 3. Pick the seam

A seam is the place a test can enter the system and see the behaviour
without reaching through the UI or the network. Choose, in order:

1. a seam the project already tests through;
2. the highest seam that can see the behaviour (a route handler, a use case,
   a command entry point) rather than an internal helper;
3. a new seam only when neither exists, and then say what it costs and hand
   the new shared surface to govern if it becomes part of the shape.

Aim for **one seam per codebase area**, not one per ticket. A ticket that
needs a second seam says why in the spec. Testing through a lower seam than
necessary locks internals the owner did not decide.

## 4. Write the spec

Append `references/spec-template.md` (next to this file) below the
`<!-- spec continues here -->` line of the feature file and fill it in. Do
not rewrite the half above the line: a change there is a change of
decision and goes back to `grill`. Keep the spec half to one page plus the
ticket table. Together the file holds:

- **Problem, Who, Stories, Rules, Refusals, Edge cases** — from `grill`.
  The numbered stories are the sentences a reviewer checks the diff
  against; every story is closed by at least one ticket.
- **Solution** — the shape of the answer in two or three sentences.
- **Rules and ADRs to keep** — rule ids from `rules.json` (not prose
  restatements) and the ADR paths. A ticket that cannot name one says
  `none` and why.
- **Seams** — the seam chosen in step 3, and the one existing test that
  enters through it.
- **Out of scope** — what a reader might expect and will not get.
- **Acceptance criteria** — checked by a command, a test name or an
  observation, each written so two people would agree whether it passed.
  Each confirmed worked example from `Rules` and `Edge cases` becomes one;
  `build-unit` writes them as failing tests first.
- **Tickets** — the table from step 5.

Never put file paths or code in the behaviour sections: they go stale before
the work ends. Paths belong in a ticket's "where" only when the decision
already fixed them.

## 5. Cut tickets

A ticket is a vertical slice: it changes every layer the behaviour needs
(code, migration, test, error code, wiring) and ends with something the
check or a test can see. Size it to finish in one context window — one
behaviour, its test, and the wiring. If it needs two behaviours, split it.

Every ticket has:

- an id (`T1`, `T2`, …), a one-line behaviour and the story numbers it
  closes;
- the rule ids it must keep, or `none` and why;
- acceptance criteria copied from the spec (only the ones it closes);
- `Blocked by:` the ticket ids that must land first, or `none`;
- `Who:` `agent` when an agent can take it from start to green check
  alone, or `owner` when it needs a person during the work: an approval
  (money, deleting data, permissions, schema, public contract), a
  credential, a design call or a manual test. Say which in a few words.

Order by blockers, not by layer. A pre-factor ticket comes first when the
work needs a rename, a shared seam or a schema change that every later ticket
would otherwise repeat. An `owner` ticket is never started by an agent until the owner says go.

For a wide refactor (a rename across the repo), do not force every ticket
green: write it as expand → migrate in batches → contract, and hand the
execution to the refactor skill. The spec records the three phases;
the tickets follow them.

## 6. Check the spec before handing it over

- Every ticket has acceptance criteria that can be checked, at least one
  rule id (or `none` and why), and a blocker that names a real ticket.
- The seam is one, existing if possible, and the test that uses it is named.
- No sentence describes a file layout that the record has not fixed.
- Nothing in the spec asks the owner a question already answered in an ADR,
  `interview.md` or this conversation.
- The first ticket is startable today: its blockers are done or `none`.
- Every story number appears in at least one ticket, and every ticket has a
  `Who`.

## 7. Confirm the cut

Show the owner the ticket table in one message and ask one question with
three things to check: is each ticket the right size, is the order (the
blockers) right, and is each `agent` / `owner` mark right. Recommend the
cut you made. Change the table on the owner's corrections, then set
`Status: accepted` on the spec half. Owner unreachable → leave it `draft`,
put the question in `QUESTIONS.md`, and hand over only the tickets marked
`agent` whose blockers are `none`.

The tickets live in the spec file. Publish them to the project's issue
tracker only when the owner asks: one issue per ticket in blocker order,
each with the behaviour, its acceptance criteria, the rule ids, `Blocked
by` as links to the issues already made, the `Who` mark as a label, and the
spec path; then write each issue's link into the table. The file stays the
source; an issue edited later does not change the spec.

## 8. Hand off

The next ticket whose blockers are all done goes to `build-unit`, with the spec path and the ticket id.
When the work is a restructure, it goes to `refactor`. Do not start coding
here, and do not close tickets: the skill that builds them does. When all
tickets are done, `verify` shows the feature works, then `review` checks the
diff against this spec.

## Report

The spec path, the seam chosen, the ticket table with blockers and `Who`,
what the owner changed in the cut, the first startable ticket, and every
assumption or missing decision. Keep it short;
the spec holds the detail.
