---
name: add-unit
description: >-
  Add a new unit to a project — an API module, a web route or feature slice,
  a mobile screen or feature, a job — by copying the project's own template
  and renaming it, then turning the copy into the real thing and wiring it
  in, so the new unit looks like every other one. Use whenever the user asks
  for a new feature area, page, screen, module, domain or job — "add
  suppliers", "we need a settings screen", "create a module for invoices",
  "เพิ่ม module", "ทำหน้าใหม่", "ทำ feature ใหม่", "สร้าง domain" — even when
  they only describe what it does, including "build the booking part" or
  "add a system for X" when X is a new area of the project. Not for changing a unit that exists
  (change-unit) or for deciding conventions (conventions).
---

# Add a unit

A unit written from memory looks like whatever the agent last read. A unit
copied from the project's template looks like the project. So: copy, rename,
then make it real.

## 1. Read the record

Read `.conventions/rules.json` (`units`, `templates`, `check`), then every
ADR it names that touches what this unit will do (deletes, time, money,
errors, auth, data it owns), `QUESTIONS.md` if present, `AGENTS.md` and
`CONTEXT.md` if present. The template shows the shape; the ADRs hold the
decisions the template cannot show. A request that crosses one ("cancel" vs
a soft-delete decision) follows the ADR.

- No `.conventions/` → stop and say so: the project has not decided what a
  unit is. Offer the conventions skill. Do not invent a layout.
- The request needs something the conventions do not decide (the first unit
  that takes payments, the first that is public) → stop on that one point
  and hand it to conventions; continue once it is decided.

## 2. Name it

Use the term from `CONTEXT.md` if one exists; otherwise ask, once, for the
name if the request is ambiguous. Match the singular/plural and casing the
existing units use.

## 3. Copy and rename

Copy the template directory to the place `units.at` names, then rename every
occurrence of the template's name (files, identifiers, routes, table names,
permission or error codes) in every case form it appears in (`Tag`, `tag`,
`tags`, `TAG`). Grep the copy for the template's name afterwards; zero hits.
Never write the unit's files from scratch, and never copy from a real unit
when a template exists.

## 4. Make it real

Replace the template's example fields and behaviour with what the request
asks for, following the pattern the template shows — do not introduce a
second way of doing something the template already does. Add whatever the
rules say a unit ships with (migrations, tests, a permission, a route
registration). Wire it in at `units.wiring`.

## 5. Check

Run the project's `check`. It must pass. If it fails on a rule, fix the unit,
never the rule; if the rule itself seems wrong, say so and leave it to
conventions. Then read each `proseOnly` rule in `rules.json` against the new
unit — no check can see these — and say, per rule, whether the unit keeps it.
Report what was created, what was wired, the check result and the `proseOnly`
verdicts.
