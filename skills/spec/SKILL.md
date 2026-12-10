---
name: spec
description: >-
  Turn a decision the owner already accepted into one short spec and a set of
  tickets that can each be built and reviewed on their own. Use after
  conventions records a decision, or when the owner asks to plan a feature
  before code — "write a spec", "break this into tickets we can build one by
  one", "plan the implementation of X before anyone codes", "what are the
  steps to add X", "break this feature into tickets", "plan the
  implementation", "what are the steps for this feature", "แตก ticket",
  "วางแผนพัฒนา", "ทำ spec ก่อนลงมือ", "แบ่งงานเป็นก้อน". The spec names the
  behaviour, the rules and ADRs it must keep (by rule id), the one seam the
  tests use, what is out of scope, acceptance criteria, and each ticket's
  blocker. Not for interviewing the owner about conventions (conventions),
  for building the unit (add-unit/change-unit), or for restructuring code
  (refactor). Do not publish to a tracker.
---

# Spec

A decision recorded in an ADR says what should be true. It does not say what
to build first, where the test goes, or when the work is complete. Without
that middle step an agent reads the ADR, guesses, and the review has nothing
to compare the diff with. A spec is that middle step: short, tied to rule
ids, and cut into tickets that each fit one sitting.

This skill does not interview the owner again. The decision was taken in
conventions; the spec is how it becomes work.

## 1. Read the record

Read `.conventions/rules.json`, every ADR the work touches, `GLOSSARY.md` (or
`CONTEXT.md`), `QUESTIONS.md`, `AGENTS.md`, and the existing `docs/specs/` so
a second spec does not contradict the first. Read the units the work will
touch.

No `.conventions/` → say so. A spec without recorded rules has nothing to
keep, and its tickets cannot cite anything; offer the conventions skill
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
   the new shared surface to conventions if it becomes part of the shape.

Aim for **one seam per codebase area**, not one per ticket. A ticket that
needs a second seam says why in the spec. Testing through a lower seam than
necessary locks internals the owner did not decide.

## 4. Write the spec

Copy `references/spec-template.md` (next to this file) to
`docs/specs/<YYYY-MM-DD>-<slug>.md` and fill it in. Keep it to one page plus
the ticket table. It holds:

- **Problem** — what is wrong or missing today, for whom.
- **Solution** — the shape of the answer in two or three sentences.
- **User-visible behaviour** — what someone can do after this that they
  cannot do now; the sentences a reviewer checks the diff against.
- **Rules and ADRs to keep** — rule ids from `rules.json` (not prose
  restatements) and the ADR paths. A ticket that cannot name one says
  `none` and why.
- **Seams** — the seam chosen in step 3, and the one existing test that
  enters through it.
- **Out of scope** — what a reader might expect and will not get.
- **Acceptance criteria** — checked by a command, a test name or an
  observation, each written so two people would agree whether it passed.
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

- an id (`T1`, `T2`, …) and a one-line behaviour;
- the rule ids it must keep, or `none` and why;
- acceptance criteria copied from the spec (only the ones it closes);
- `Blocked by:` the ticket ids that must land first, or `none`.

Order by blockers, not by layer. A pre-factor ticket comes first when the
work needs a rename, a shared seam or a schema change that every later ticket
would otherwise repeat. Mark tickets that need the owner's yes (money,
deleting data, permissions, schema, public contract) before they start.

For a wide refactor (a rename across the repo), do not force every ticket
green: write it as expand → migrate in batches → contract, and hand the
execution to the refactor/reshape skill. The spec records the three phases;
the tickets follow them.

## 6. Check the spec before handing it over

- Every ticket has acceptance criteria that can be checked, at least one
  rule id (or `none` and why), and a blocker that names a real ticket.
- The seam is one, existing if possible, and the test that uses it is named.
- No sentence describes a file layout that the record has not fixed.
- Nothing in the spec asks the owner a question already answered in an ADR,
  `interview.md` or this conversation.
- The first ticket is startable today: its blockers are done or `none`.

## 7. Hand off

The next ticket whose blockers are all done goes to `add-unit` (a new area)
or `change-unit` (an existing one), with the spec path and the ticket id.
When the work is a restructure, it goes to `refactor`. Do not start coding
here, and do not close tickets: the skill that builds them does. When all
tickets are done, `verify` shows the feature works, then `review` checks the
diff against this spec.

## Report

The spec path, the seam chosen, the ticket table with blockers, the first
startable ticket, and every assumption or missing decision. Keep it short;
the spec holds the detail.
