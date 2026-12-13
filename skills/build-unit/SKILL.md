---
name: build-unit
description: >-
  Build any code change inside a project's units the way the project already
  builds them: a new unit (an API module, a web route or feature slice, a
  mobile screen, a job) copied from the project's own template, a change to
  an existing one following that unit's own pattern, or a bug fixed from a
  failing reproduction. One skill from request to green check; formerly
  add-unit and change-unit. Takes work whose behaviour is decided: a ticket,
  an accepted feature file, or a request that states the rule; a new area
  whose rules nobody has decided goes to grill first. Use for every feature or change, however small,
  because a small change is where a second way of doing things slips in —
  "add suppliers", "we need a settings screen", "build the booking part",
  "add a cancel endpoint to orders", "customers need a phone number", "refuse
  an order over the limit", "cart total returns NaN, fix it", "is this module
  getting too big", "add a module", "build a new page",
  "add a field", "add a condition", "fix this bug", "does this module need
  refactoring". Not for deciding conventions (govern), deciding what an undecided
  feature must do (grill), restructuring without
  changing behaviour (refactor), the same mistake a second time (correct), or
  planning a feature into tickets (spec).
---

# Build a unit

Code written from memory looks like whatever the agent last read. Code
copied from the template, or written as a sibling of what the unit already
does, looks like the project. Every kind of change takes the same path:
read the record, pick the path, build, check.

## 1. Read the record

Read `.conventions/rules.json` (`units`, `templates`, `check`), every ADR it
names that touches the work (deletes, time, money, errors, auth, data
ownership), `QUESTIONS.md`, `AGENTS.md` and `GLOSSARY.md` (or `CONTEXT.md`)
if present, and any spec or ticket that covers it: its acceptance criteria
are part of done. For an existing unit, read the whole unit. The template
and the unit show the shape; the ADRs hold the decisions they cannot show.
A request that crosses one follows the ADR — a "cancel" that hard-deletes
in a project that decided to keep history is the common case.

- No `.conventions/` and a new unit → stop: the project has not decided what
  a unit is. Offer the govern skill; do not invent a layout. For an
  existing unit, follow its own pattern and say that nothing records it.
- The work needs a decision the record does not make (the first payment,
  the first soft delete, the first public route) → hand that point to
  govern ("Point (one open decision)"). In a project set up small this
  is normal. Stop for money, deleting data, permissions, a schema or a
  public contract; otherwise take the narrowest local choice, comment it,
  and list it for govern. The policy is
  `govern/references/escalation.md` in the same skills folder. A rule
  that points to a file that does not exist (`QUESTIONS.md Q1`) is
  reported, not guessed around.
- The behaviour itself is undecided (who may do it, the limit, what is
  refused) and no spec, ADR or the request states it → stop and offer the
  grill skill; a business rule guessed in code becomes the rule.

## 2. Pick the path

- **New** — a new area, page, screen, module or job that no unit holds →
  step 3.
- **Change** — anything an existing unit does differently afterwards: a
  function, field, endpoint, rule, limit, state → step 4.
- **Bug** — the unit does something its spec, ADRs or tests say it should
  not → step 5. If the same mistake happened before (a revert, an earlier
  fix of the same thing), stop: that is the correct skill.

One request can touch several units; take each through its own path.

**New and Change go one test at a time.** List the behaviours first: each
rule or acceptance criterion of the ticket, with its worked examples. Then,
for one behaviour, write its test at the seam the spec names (or the one the
unit's tests already use), see it fail for the right reason (missing
behaviour, not a typo or a broken import), write only the code that passes
it, and take the next. Tests written all at once check the code you imagined,
not the code the first one taught you to write.

A test is worth keeping when:

- it goes through the unit's public entry and would survive a rewrite inside;
- its expected value comes from the feature file's example, never computed
  the way the code computes it, so the two can disagree;
- a fake stands only at an outside edge (network, clock, another system)
  and returns what the real one returns, taken from its docs, its types or a
  recorded reply; code in this unit is never mocked.

A behaviour no test can reach is driven through the feature map
(`docs/verify/feature-map.md`) when it exists, and is otherwise named in the
report as not reachable.

## 3. New: copy, rename, make real

**Name it** with the term from `GLOSSARY.md` (or `CONTEXT.md`); otherwise
ask once if the request is ambiguous. Match the singular/plural and casing
the existing units use.

**Copy and rename.** Copy the template's unit folder to the place
`units.at` names (when the template directory mirrors project paths, such
as `templates/feature/src/features/sample-item/`, copy the innermost unit
folder), creating the `units.at` parent if this is the first unit. Rename
every occurrence of the placeholder (`templates[].placeholder`, or the unit
folder's name) — files, identifiers, routes, table names, permission or
error codes — in every case form (`Tag`, `tag`, `tags`, `TAG`); a name with
one form for singular and plural, like `staff`, keeps identifiers apart the
way the template does (`staffList`). Grep the copy for the placeholder
afterwards: zero hits. Never write the unit's files from scratch, and never
copy from a real unit when a template exists. No template (a project set up
quick has none) → copy the closest existing unit the same way and say so in
the report.

**Make it real.** Replace the template's example fields and behaviour with
what the request asks for, following the pattern the template shows; do not
introduce a second way of doing something the template already does. If
the template and the existing units disagree, follow the template and
report the contradiction for govern. Add whatever the rules say a
unit ships with (migrations, tests, a permission, a route registration) and
wire it in at `units.wiring`. Then step 6.

## 4. Change: follow the sibling

**Find the pattern.** Find the closest thing the unit already does (an
endpoint, field, rule) and follow its path through every layer it touches;
the change should look like its sibling. If the unit does the same thing two
ways, follow the way the ADRs or rules name; if neither does, ask which and
suggest recording the answer through govern. Nothing like it yet (the
unit's first validation, its first error) → follow the template and the
ADRs; with neither, it is a missing decision (step 1).

**Blast radius.** Before editing, list what the change reaches: every
caller of the function, route, field or value that moves; units that read
the same table, event or message; tests and fixtures that assert the old
behaviour; a public surface another system reads. Say which fact makes each
caller safe, and prove the doubtful ones by reading the call or running the
test. A change that breaks a public contract stops for the owner.

**Change** every place the sibling touches: code, migration, tests, error
codes, permissions, API spec, copy. Never reach into another unit's
internals; use the boundary the rules name. Then step 6.

## 5. Bug: reproduce first

1. **Reproduce** before touching code: a test in the project's runner that
   fails for the reported reason, at the seam the unit's tests already use.
   When no test can reach it, use the feature map (`docs/verify/feature-map.md`), when it exists, to drive it and
   save the failing evidence. No reproduction → report what was tried and
   stop; a fix you cannot see fail is a guess.
2. **Find the cause**, not the line that shows it. Name the competing
   causes and rule each out with evidence (the failing test, a log, the
   data), not by reading alone. It comes and goes, it is slow, it worked in
   an earlier version, or two causes are still standing → follow
   `references/hard-bugs.md`.
3. **Fix** it as a change (step 4): the sibling pattern and the blast
   radius hold the same way.
4. **Run the reproduction again**; it passes, and the tests around it still
   do. Name the mistake in one line in the commit message and the report,
   so a second occurrence can be found later by the correct skill.

## 6. Shared code

Before writing a helper, component, hook or type in any path, search the
shared places (`units.shared`) for one that does it and use it, or add a
variant the way the record says. If the same code exists only inside
another unit, do not copy it: offer the refactor skill to move it to shared
first. If the owner wants the work now, copy once, mark the copy with a
comment naming the original, and list it in the report.

## 7. Health

For a changed unit, say plainly if it has outgrown its shape: it holds real
business rules in a shape the record calls "lean", it talks to many
other units, or one file carries most of it. Recommend the move; do not do
it unasked. When the owner wants it done, that is the refactor skill.

## 8. Check

Run the project's `check`; it must pass. Fix the code, never the rule: this
skill never edits `.conventions/`, `docs/adr/`, `AGENTS.md` or `CLAUDE.md`.
If a rule itself seems wrong, say so and leave it to govern.

When a unit folder under `units.at` was added, renamed or removed, also run
the project's prove copy (`python3 .conventions/prove.py --root . --verify`,
the command CI runs) when it exists: the folder changes what each enforced
rule covers, and a new unit no rule touches fails there even when `check`
passes. Hand a missing `covers` or `exempt` to govern; do not edit the
record here. If `rules.json` still has a template `sample` and this was the
first real unit, say so: govern should point the probes at the real
unit.

Then read what no check enforces (`candidate` and `off` rules, and
the `Not checked:` lines of the ADRs you read) against the diff and say, per
rule, whether the work keeps it. Report what was created or changed, what
was wired, the check result, those verdicts, and every choice the record
did not settle. Then hand it to `review` as the Flows say (always for a
feature or a bug; for a small change only when a user can see it); review
also runs the feature, since a green check is not evidence that it runs.
