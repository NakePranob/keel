---
name: grill
description: >-
  Interview the owner about what a feature must do before anyone plans or
  builds it: who uses it, what they can do, the business rules and limits,
  what is refused and why, the edge cases with worked examples, and the
  words the domain uses. Writes the answers to one feature file the spec
  skill continues, adds terms to `GLOSSARY.md`, and records a business rule
  that outlives the feature as an ADR. Use when a feature or business rule
  is not decided yet, when the request is a wish rather than behaviour, or
  when the owner asks to be questioned — "grill me on this feature", "ask
  me what you need before we build booking", "we want customers to cancel,
  figure out the rules", "what should happen when stock runs out", "define
  the refund policy", "what does 'member' mean here", "ถามให้ครบก่อนทำ
  feature", "ช่วยคิด requirement", "กฎการยกเลิกควรเป็นยังไง", "เก็บ requirement".
  Not for how code is built, errors, layers or checks (govern), for planning
  an accepted feature into tickets (spec), or for building it (build-unit).
---

# Grill

A feature that reaches code undecided gets decided by whoever writes the
first line, and every later unit copies that guess. This skill asks the
owner what the feature must do, one round of questions at a time, until the
answers would no longer change what gets built. The result is a decision the
`spec` skill turns into tickets without asking again.

This skill decides behaviour and business rules. How the code is built
(units, layers, errors, money format, checks) belongs to `govern`; a
question about it goes there, written down, never answered here.

## 1. Read before asking

The request; `GLOSSARY.md`; `docs/adr/`; `docs/specs/` (an earlier feature
may already decide part of this); `.conventions/rules.json`,
`QUESTIONS.md` and `AGENTS.md`; the README; the units the feature will touch
and their tests, which show what the code does today. Answer every fact
question yourself from these; ask the owner only what the project cannot
answer.

A feature file for this feature already exists → continue it from its
`Interview` section; do not re-ask what it records.

## 2. Draw the tree

From the request and what you read, list the questions the feature opens,
each under the one it depends on. The usual branches:

- **Who** — which kinds of user or system act; what each may and may not do.
- **What** — each thing someone can do afterwards, as a story: "A customer
  can cancel a booking up to 2 hours before it starts."
- **Rules** — limits, windows, amounts, states and the moves between them,
  who may claim something one at a time (a slot, a seat, stock).
- **Refusals** — what is refused, what the user is told, and what stays as
  it was.
- **Edge cases** — the boundary of each rule, the same action twice, two
  people at once, a partial failure, data from before the feature existed.
- **Words** — each term the owner uses that the glossary lacks or uses
  differently.

## 3. Ask in rounds

Use `references/grilling.md`: ask the frontier (at most five questions whose
parents are decided), each with what the code does today, two or more
options with their cost, and your recommendation first. Write each answer
to the feature file's `Interview` section as it arrives.

Turn every rule into a worked example the owner confirms, with numbers:
"booking at 14:00, cancel at 12:01 → refused, `CANCEL_TOO_LATE`; cancel at
11:59 → refunded in full". An example the owner confirms is the acceptance
the spec copies; a rule with no example is not decided.

Stop when an answer would no longer change a story, a rule, a refusal, an
edge case or a term. Wording, colours and layout are design, not this
interview: list them as out of scope.

Owner unreachable → write the open frontier to `QUESTIONS.md` with options
and recommendation, mark the feature file `Status: proposed`, and continue
on the recommendations. Only the owner accepts.

## 4. Record

1. **The feature file** — copy `references/feature-template.md` to
   `docs/specs/<YYYY-MM-DD>-<slug>.md` and fill the sections above the line
   `<!-- spec continues here -->`: problem, who, stories, rules with their
   examples, refusals, edge cases, out of scope, and the interview. The
   `spec` skill fills the rest of the same file.
2. **`GLOSSARY.md`** — this skill owns it. Add each term decided here: one
   line of meaning, what it is not, and the code name if one exists. Create
   the file when the project has none; change an existing term only with
   the owner's yes, and list every place that used the old meaning.
3. **A lasting business rule** — a rule other features must also keep (a
   cancellation window, who may refund, a stock limit) gets an ADR in
   `docs/adr/` (next number, the same log `govern` writes) and a
   `rules.json` entry like any decision. It is usually held by a test at
   the unit's seam, not by lint; until that test exists it is `candidate`
   with a `revisit` date. A rule that only this feature uses stays in the
   feature file.
4. **Questions for govern** — a question about how code is built goes to
   `QUESTIONS.md` addressed to `govern`, never decided here.

Set `Status: accepted` only on the owner's yes to the whole file, read back
in one message.

## Done when

- [ ] Every story, rule and refusal has a confirmed worked example.
- [ ] Every term the stories use is in `GLOSSARY.md`.
- [ ] A rule other features must keep has an ADR and a `rules.json` entry.
- [ ] The feature file is `accepted`, or `proposed` with its questions in
      `QUESTIONS.md`.
- [ ] Nothing about layout, layers, errors or checks was decided here.

## Report

The feature file path and status, the stories, the new terms, any ADR, what
is still open and for whom, and the next step: the `spec` skill on this
file.
