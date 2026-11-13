---
name: change-unit
description: >-
  Change a unit that already exists — a module, feature, route, screen or job —
  the way that unit already does it, and say when it has outgrown its shape.
  Use it for every change to what an existing feature does, however small
  (even when the request is one sentence of business rule, like "cancel at
  least 2 hours before"):
  a new function, field, endpoint, rule, limit, validation, search, filter or
  state, even a one-liner, because a small change is where a second way of
  doing things slips in. Use it too when the user asks whether a unit is too
  big or needs refactoring or splitting. Works in any language or project
  type. Triggers include "add a cancel endpoint to orders", "customers need a
  phone number", "refuse an order over the limit", "add removeLine to the
  cart", "let catalog search by name", "is this module getting too big",
  "เพิ่ม endpoint", "เพิ่ม field", "เพิ่มเงื่อนไข", "แก้ให้ค้นหาได้",
  "module นี้ควร refactor ไหม". Not for a brand-new unit (add-unit), for
  deciding conventions (conventions), or for fixing a bug where behaviour
  should stay as specified.
---

# Change a unit

## 1. Read the record and the unit

Read `.conventions/rules.json`, every ADR it names that touches the change
(deletes, time, money, errors, auth, data ownership), `QUESTIONS.md` if
present, `AGENTS.md`, `CONTEXT.md` if present, and the whole unit being
changed. A change that looks like a small sibling can still cross an ADR: a
"cancel" that hard-deletes in a project that decided to keep history is the
common one. Follow the ADR, not the sibling. If there is no `.conventions/`,
follow the unit's own existing pattern and say that nothing records it.

If the change needs a decision the conventions do not make (the first soft
delete, the first public route, a new shared value), stop on that point and
hand it to conventions.

## 2. Find the pattern

Find the closest thing the unit already does (an existing endpoint, field,
rule) and follow its path through every layer it touches. The change should
look like a sibling of it. If the unit does the same thing two ways, follow
the way the ADRs or rules name; if neither does, ask which, and suggest
recording the answer through conventions.

## 3. Change

Make the change in every place the sibling touches: code, migration, tests,
error codes, permissions, API spec, copy. Do not reach into another unit's
internals; use the boundary the rules name.

## 4. Health

Say plainly if the unit has outgrown its shape: it now holds real business
rules in a shape the conventions call "lean", it talks to many other units,
or one file carries most of it. Recommend the move; do not do it unasked.

## 5. Check

Run the project's `check`; it must pass. Fix the code, never the rule.
Then read each `proseOnly` rule in `rules.json` against the diff — no check
can see these — and say, per rule, whether the change keeps it. Report what
changed, the check result and the `proseOnly` verdicts.
