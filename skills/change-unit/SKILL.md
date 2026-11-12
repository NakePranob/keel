---
name: change-unit
description: >-
  Change a unit that already exists — add an endpoint, field, rule, state,
  screen element or job step — the way that unit already does it, and say
  when the unit has outgrown its shape. Works in any language or project
  type. Use whenever the user asks to change what an existing feature does —
  "add a cancel endpoint to orders", "customers need a phone number",
  "refuse an order over the limit", "เพิ่ม endpoint", "เพิ่ม field",
  "เพิ่มเงื่อนไข", "แก้ให้ยกเลิกได้" — or asks whether a unit needs
  refactoring ("module นี้ควร refactor ไหม"). Not for a brand-new unit
  (add-unit) or for deciding conventions (conventions).
---

# Change a unit

## 1. Read the record and the unit

Read `.conventions/rules.json`, the ADRs it names, `AGENTS.md`, `CONTEXT.md`
if present, and the whole unit being changed. If there is no `.conventions/`,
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
Report what changed and the check result.
