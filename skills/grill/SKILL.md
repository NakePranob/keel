---
name: grill
description: >-
  Interview the owner relentlessly about what a feature must do, before
  anyone plans or builds it, until nothing is left assumed, and write its
  spec: rules with worked examples. Use when a feature, business rule or
  policy is still a wish or undecided, when a domain word is unclear, when
  the owner wants a spec written, or asks to be grilled or questioned. How
  code is built is govern; cutting a settled feature into work is tickets.
---

# Grill

Run the interview in `references/grilling.md` about what this feature must do,
and sharpen the project's own language while you do it. Read that file first:
it is the method. The result is a set of confirmed rules that `tickets` and
`build-unit` work from without asking again.

The subject is behaviour and business rules. How code is built (units, layers,
errors, checks) belongs to `govern`: write such a question in `QUESTIONS.md`
for it.

## 1. Read before asking

The request, `GLOSSARY.md` (or `CONTEXT.md`), `docs/adr/`, `docs/specs/`,
`QUESTIONS.md`, the README, and the units the feature touches with their
tests. This feature
already has a spec that is not `built` → continue it from what it leaves open.
A `built` one says what was decided then; the code and its tests say what is
true now.

## 2. Interview

Grow the tree from this feature, not from a checklist: picture it in use by
each person it touches, from the first time to the day something goes wrong,
and ask what would have to be decided for that picture to be complete.

Along the way:

- **Challenge the words.** A term that conflicts with the glossary or with the
  code is called out at once: "the glossary says a cancelled order is kept, you
  seem to mean deleted. Which?" A vague or overloaded one gets a precise name
  proposed.
- **Invent scenarios.** Put real values into a rule and push them to where it
  might break, so the owner has to say exactly where one case ends and the next
  begins.
- **Check claims against the code.** When the owner says how something works
  and the code disagrees, show both and ask which is right.

Read every rule back as an example with real values: "`packed` order →
cancelled; `shipped` → refused `ORDER_SHIPPED`, order unchanged". It is decided
when the owner has confirmed the example.

## 3. Does it need a spec?

Decide it at the first answer: will anyone who is not in this chat have to
work from these answers? A later session and another agent are both someone who
is not here.

- **No**: the owner wants it built here, now, in one sitting, or there is
  nothing to build (a word, a policy that lives in a row) → no spec, even when
  some answers are your recommendation. Read the rules back with their examples
  in one message for the owner's yes; `build-unit` turns each example into a
  test, and from then on the test is where the rule lives. Step 6 still
  applies.
- **Yes, or you cannot tell** → write one. An answer that is lost costs more
  than a short file nobody needed.

Tell the owner which, and why, in one line; they can turn it round. An
interview that grows past the answer you gave gets its file then, with
everything settled so far.

## 4. Record as you go

Each answer is written in the turn it arrives, in its one home
(`../govern/references/record.md`, "One home for each fact"):

- **The feature's rules** → the spec: copy `references/spec-template.md` to
  `docs/specs/<YYYY-MM-DD>-<slug>.md`. It is as long as the decisions are; a
  section with nothing in it is deleted. A rule holds one decision, its
  examples sit under it, and its subject's heading says where to look for it.
- **A term** → the glossary (`GLOSSARY.md`, or `CONTEXT.md` where the project
  has that one; never start a second), the moment it is settled: what it
  means, with no implementation detail. This skill owns that file; an
  existing term changes on the owner's yes.
- **A rule other features must keep too** → a row in the Rules table of
  `AGENTS.md` (`not yet` when a test could hold it, else `review`). The spec
  then names the row and gives only this feature's examples of it.
- **A reason** → the rule's own line, or an ADR (step 6).
- **What the owner left open** → `Not settled` in the spec, with your
  recommendation; `QUESTIONS.md` when there is no spec.

If the project's hook refuses an edit, put the text in `QUESTIONS.md` for the
owner to commit and leave the hook on.

## 5. Make it read as one piece

The interview wrote the rules in the order the answers came. Before asking for
the yes, rewrite the spec for someone who was not there:

1. Group the rules by subject, fold each exception into the rule it limits, and
   number them 1, 2, 3 with no letters. From the owner's yes on, a number never
   changes: tickets and tests cite it, and a later rule takes the next one.
2. Take every two rules that touch the same thing at the same time, find one
   input both apply to, and work it through both. Two different answers is a
   contradiction: the owner decides which holds.
3. Work every example through all the rules it touches, with its own numbers,
   not only the rule it sits under. One that comes out different means the rule
   or the example is wrong: the owner decides which.
4. Give the file alone, without this chat, to a fresh subagent: which
   statements cannot both be true, which had to be read twice, and where would
   two builders give the user a different result? Fix the wording yourself.
   Put what only the owner can decide to them as one more round; what they
   leave open goes under `Not settled`. Drop what the code answers or any
   builder may choose. No subagent → do it yourself, reading the file from the
   top.
5. Write `How it works` from the finished rules, and check each sentence of it
   against the exceptions: a summary that is only usually true misleads.

A rule or an example added or changed after this pass goes through steps 2 and 3
again before the yes: that is where the last contradictions get in.

`Status: accepted` is written on the owner's yes to the whole file, read back
in one message; until then it is `proposed`.

## 6. Keep the why, spec or none

Before you ask for the yes, take each question the owner answered by choosing
between real options, and ask it the three questions in
`../govern/references/adr.md`. A pick with no reason given still counts: what
each option gave or cost is what was weighed. Most fail the first question: a
limit, a status window, an error code or what a repeat call does is a small
edit with its test to put back. What gets stored or destroyed is not, for the
data already there. A feature often has one ADR, or none. Write each that
passes all three, also when there is no spec: a test keeps what was chosen,
never what was turned down.

## Report

The spec's path and status, or why there is none; the rules, new terms, the
ADRs or that no choice passed the three questions, what is still open, and
the next step: `build-unit`, or `tickets` first
when the work spans sessions or has a step that needs the owner. When the owner
wants it built now, open the build-unit skill for it: its tests-first step
turns each example into a failing test.
