---
name: grill
description: >-
  Interview the owner about what a feature must do before anyone plans or
  builds it: who can do what, the business rules and limits, what is
  refused, the edge cases, each with a worked example the owner confirms,
  and the words the domain uses. Writes one short feature file the spec
  skill continues and adds terms to `GLOSSARY.md`. Use when a feature or
  business rule is not decided yet, when the request is a wish rather than
  behaviour, or when the owner asks to be questioned — "grill me on this
  feature", "ask me what you need before we build booking", "we want
  customers to cancel, figure out the rules", "what should happen when stock
  runs out", "define the refund policy", "what does 'member' mean here",
  "ask me everything before building this feature", "help me think through
  the requirements", "what should the cancellation rules be", "gather
  requirements". Not for how code is built, errors, layers or checks
  (govern), for planning an accepted feature into tickets (spec), or for
  building it (build-unit).
---

# Grill

A feature that reaches code undecided gets decided by whoever writes the
first line. This skill asks the owner what the feature must do until the
answers would no longer change what gets built, and writes the result on
one screen that `spec` turns into tickets without asking again.

It decides behaviour and business rules only. How code is built (units,
layers, errors, checks) is `govern`'s; a question about it goes to
`QUESTIONS.md`, never answered here.

## 1. Read before asking

The request, `GLOSSARY.md`, `docs/adr/`, `docs/specs/`, `QUESTIONS.md`, the
README, and the units the feature touches with their tests. Answer every
fact question from these yourself. A feature file for this feature already
exists → continue it; do not re-ask what it records.

## 2. Ask in rounds

List what the feature leaves open: who may do it, what they can do, the
limits and windows, what is refused and what stays as it was, the edge cases
(the boundary, the same action twice, two people at once, old data), and
any word the glossary lacks. Ask the questions whose answers do not depend
on another open one, at most five per message, each with what the code does
today, two or more options with their cost, and your recommendation first.
`references/grilling.md` has the method.

Turn each rule into an example with real values and read it back:
"`packed` order → cancelled; `shipped` → refused `ORDER_SHIPPED`, order
unchanged". A rule the owner has not confirmed as an example is not decided.

Stop when an answer would no longer change a rule or a term.
Wording, colours and layout are design: list them under `Not doing`.

Talk in the owner's words. Never say seam or frontier to the
owner.

## 3. Record

1. Copy `references/feature-template.md` to
   `docs/specs/<YYYY-MM-DD>-<slug>.md` and fill everything above
   `<!-- spec continues here -->`: the numbered rules with their examples
   are the file; the owner reads them, the tests are named after them.
   Keep it to half a screen; do not restate the request as stories, and
   delete a section with nothing in it rather than writing "none".
2. Add a term to `GLOSSARY.md` only when the owner's word is ambiguous or
   the code uses a different name for it ("cancel window", not "customer").
   This skill owns that file; change an existing term only on the owner's
   yes.
3. A rule other features must also keep (who may refund, a stock limit) also
   gets a row in the Rules table of `AGENTS.md`, `not yet` until a test holds
   it, and an ADR in `docs/adr/` when it is expensive to change, surprising and
   had a real alternative. A rule only this feature uses stays in the file. If
   the project's hook refuses edits to these, put the text in `QUESTIONS.md`
   for the owner to commit; never turn the hook off.

`QUESTIONS.md` gets only what the owner can judge and has not answered: a
behaviour, a risk, a cost. A choice taken on your recommendation is marked
*rec* in the rule, not asked again.

Owner unreachable → put the open questions in `QUESTIONS.md` with your
recommendation, write `Status: proposed`, and continue on the
recommendations. `Status: accepted` only on the owner's yes to the whole
file, read back in one message.

## Report

The file path and status, its rules (the *rec* ones first), new terms, any ADR, what is still
open, and the next step: `build-unit` on this file, or `spec` first when
the work spans sessions or has a step that needs the owner. When the
owner wants it built now, open the build-unit skill for it; never build
from this file without it (its tests-first step is what turns each
example into a failing test).
