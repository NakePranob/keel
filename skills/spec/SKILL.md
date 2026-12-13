---
name: spec
description: >-
  Turn a feature the owner already accepted into a short plan of tickets
  that can each be built and reviewed on their own. Use after grill accepts
  a feature file or govern records a decision, or when the owner asks to
  plan a feature before code — "write a spec", "break this into tickets we
  can build one by one", "plan the implementation of X before anyone codes",
  "what are the steps to add X", "break this feature into tickets", "plan
  the implementation", "what are the steps for this feature", "cut tickets",
  "plan the development", "spec before building", "split the work into
  pieces". The plan names the
  rules it keeps, where the tests enter, and per ticket the feature rules
  it closes, what it waits for, and whether an
  agent can finish it alone; the owner confirms the cut. Not for deciding
  what the feature does (grill) or how code is built (govern), for building
  it (build-unit), or for restructuring code (refactor).
---

# Spec

An accepted feature says what must be true. It does not say what to build
first or when a piece is done. The plan is that middle step: a few lines and
one table, under the feature file `grill` wrote, so the rules and the
tickets are read in one place.

This skill does not ask about behaviour; that was `grill`'s. The one thing
it asks is whether the cut into tickets is right.

## 1. Read

The feature file in `docs/specs/`, `.conventions/rules.json`, the ADRs the
work touches, `GLOSSARY.md`, `QUESTIONS.md`, `AGENTS.md`, other files in
`docs/specs/` (a second plan must not contradict the first), and the units
the work touches with their tests.

- No feature file, but an accepted ADR or a request that states who, the
  rule and the refusal → copy `../grill/references/feature-template.md`,
  fill the rules from that source and cite it.
- Behaviour not decided anywhere → stop and offer `grill`; a plan over a
  guess plans the guess.
- File is `proposed` → plan it only on the owner's word.
- No `.conventions/` → say so and offer `govern`; tickets then keep no
  rule ids.

Never edit the part above `<!-- spec continues here -->`: a change there is
a change of decision and goes back to `grill`.

## 2. Where the tests enter

Pick one place per codebase area where a test can reach the behaviour
without the UI or the network: the one the project already tests through,
else the highest that sees it (a route handler, a use case, a command), and
name one existing test that enters there. A new entry point is a shared
decision: hand it to `govern`. Write it on the `Keeps:` line with the rule
ids and ADRs the work must keep.

## 3. Cut tickets

Fill the `Plan` table. A ticket is one behaviour through every layer it
needs (code, migration, test, wiring), sized to finish in one sitting.

- **Rules** — the rule numbers it closes; every rule is closed by one.
  `build-unit` names a failing test after each rule's example first.
- **After** — the tickets that must land first, or `–`. Order by this, not
  by layer; a rename or schema change every later ticket needs goes first.
- **Who** — `agent` when an agent can take it to a green check alone;
  `owner: <why>` when it needs a person during the work (money, deleting
  data, permissions, a schema, a public contract, a credential, a design
  call). An agent never starts an `owner` ticket until the owner says go.

A wide rename is expand → migrate in batches → contract, handed to
`refactor`.

No file paths or code above the table; they go stale before the work ends.

## 4. Confirm the cut

Show the table and ask one question: is each ticket the right size, the
order right, and each `agent` / `owner` right? Recommend yours. Apply the
corrections and fill `Cut confirmed:`. Owner unreachable → `not yet` with
the question in `QUESTIONS.md`; hand over only `agent` tickets with nothing
before them.

Tickets live in the file. Publish them to the issue tracker only when the
owner asks: one issue per ticket in order, with the behaviour, the rules
it closes with their examples, `After` as links, `Who` as a label and the file path; add an
`Issue` column with the links. The file stays the source.

## 5. Hand off

The next ticket with nothing left before it goes to `build-unit` with the
file path and ticket number. Do not code or close tickets here. When all are
done, `review` checks the diff and runs the feature against this file.

## Report

The file path, the `Keeps:` line, the table, what the owner changed, the
first startable ticket, and anything still open. Talk in the owner's words:
not seam or probe.
