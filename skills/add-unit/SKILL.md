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
  "add a system for X" when X is a new area of the project, and even when the
  feature looks small enough to write directly ("add a reviews feature so
  customers can rate products"): in a project with `.conventions/`, a new
  area written by hand drifts from the template. Not for changing a unit that exists
  (change-unit), restructuring existing code (refactor), or deciding
  conventions (conventions).
---

# Add a unit

A unit written from memory looks like whatever the agent last read. A unit
copied from the project's template looks like the project. So: copy, rename,
then make it real.

## 1. Read the record

Read `.conventions/rules.json` (`units`, `templates`, `check`), then every
ADR it names that touches what this unit will do (deletes, time, money,
errors, auth, data it owns), `QUESTIONS.md` if present, `AGENTS.md` and
`GLOSSARY.md` (or `CONTEXT.md`) if present. If a spec or ticket covers this
unit, read it too: its acceptance criteria are part of done. The template
shows the shape; the ADRs hold the
decisions the template cannot show. A request that crosses one ("cancel" vs
a soft-delete decision) follows the ADR.

- No `.conventions/` → stop and say so: the project has not decided what a
  unit is. Offer the conventions skill. Do not invent a layout.
- The request needs something the conventions do not decide (the first unit
  that takes payments, the first that is public) → hand that point to
  conventions ("Point (one open decision)"). In a project set up small this is
  normal, not a failure. Stop for money, deleting data, permissions, a
  schema or a public contract; otherwise take the narrowest local choice,
  comment it, and list it for conventions. The full policy is
  `conventions/references/escalation.md` in the same skills folder. A rule
  that points to a file that does not exist (`QUESTIONS.md Q1`) is reported,
  not guessed around.

## 2. Name it

Use the term from `GLOSSARY.md` (or `CONTEXT.md`) if one exists; otherwise ask, once, for the
name if the request is ambiguous. Match the singular/plural and casing the
existing units use.

## 3. Copy and rename

Copy the template's unit folder to the place `units.at` names (when the
template directory mirrors project paths, such as
`templates/feature/src/features/sample-item/`, copy the innermost unit
folder, not the mirror), then rename every occurrence of the template's
placeholder name (`templates[].placeholder`, or the unit folder's name;
create the `units.at` parent if this is the first unit; a name with one
form for singular and plural, like `staff`, keeps identifiers apart the
way the template does with a suffix such as `staffList`) (files, identifiers, routes, table names,
permission or error codes) in every case form it appears in (`Tag`, `tag`,
`tags`, `TAG`). Grep the copy for the template's name afterwards; zero hits.
Never write the unit's files from scratch, and never copy from a real unit
when a template exists.

## 4. Make it real

Replace the template's example fields and behaviour with what the request
asks for, following the pattern the template shows — do not introduce a
second way of doing something the template already does. If the template
and the existing units do the same thing differently (data passed in vs
kept inside), follow the template and report the contradiction for
conventions.

Before writing a helper, component, hook or type, search the shared places
(`units.shared`) for one that does it and use it, or add a variant the way
the conventions say. If the same code exists only inside another unit, do
not copy it: say so, and offer the refactor skill to move it to shared
first. If the owner wants the unit now, copy once, mark the copy with a
comment naming the original, and list it in the report. Add whatever the
rules say a unit ships with (migrations, tests, a permission, a route
registration). Wire it in at `units.wiring`.

## 5. Check

Run the project's `check`. It must pass. If it fails on a rule, fix the unit,
never the rule; if the rule itself seems wrong, say so and leave it to
conventions. This skill never edits `.conventions/`, `docs/adr/`,
`AGENTS.md` or `CLAUDE.md`.

Then run the project's prove copy (`python3 .conventions/prove.py --root .
--verify`, the same command CI runs) when it exists. A new unit changes what
`units.at` matches, so one that no enforced rule touches fails there even
when `check` passes. Do not edit `rules.json` to add `covers` or `exempt`:
hand that to conventions and say so in the report. Then read each rule that
no check enforces (`proseOnly`, `open`, `deferred`, `candidate`, and anything
marked `proposed`) against the new unit and say, per rule, whether the unit
keeps it. Report what was created, what was
wired, the check result, those verdicts, and every choice the record did not
settle. If `rules.json` still has a template `sample` and this was the first
real unit, say so: conventions should point the probes at the real unit and
keep `sample` as the template's build path.

Then show it works: run the app and drive the unit's own behaviour through
`verify`, and hand the diff to `review` when the owner asks for a review. A
green check is not evidence that the feature runs.
