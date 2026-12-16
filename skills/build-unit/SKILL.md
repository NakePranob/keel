---
name: build-unit
description: >-
  Build or change code in a project the way that project already does it,
  one failing test at a time. Open it before writing any feature, change or
  bug fix, however small: add a feature, module, page or endpoint, add a
  field, refuse or limit something, fix a wrong result, build a ticket or an
  accepted spec, or answer whether a unit has outgrown its shape. A
  feature whose rules nobody has stated goes to grill first, restructuring
  without changing behaviour to refactor, the same mistake a second time to
  correct.
---

# Build a unit

Code written from memory looks like whatever the agent last read. Code
copied from the model unit, or written as a sibling of what the unit already
does, looks like the project. Every kind of change takes the same path:
read the record, pick the path, build, check.

## 1. Read the record

Read `AGENTS.md` at the root and in every folder above the files you will
change: Structure, Rules, and whatever Read first names for this work. Rules
lists only what the check does not catch. Run `ls docs/adr`: a file name says
what was decided, so open the ones that touch the work. Read `QUESTIONS.md`
and `GLOSSARY.md` (or `CONTEXT.md`) if present, and the spec or ticket that
covers it: its rules are part of done. A spec marked `built` is what was decided
then; where the code and its tests differ, they are what is true now. Structure names the
**model unit**, the one new units are copied from. For an existing unit, read
the whole unit. The code shows the shape; an ADR shows why it was chosen and
what was turned down. A request that crosses one follows the ADR — a "cancel"
that hard-deletes in a project that decided to keep history is the common
case.

- No Structure recorded and a new unit → stop: the project has not decided
  what a unit is. Offer the govern skill. For an existing unit, follow its own
  pattern and say that nothing records it.
- The work needs a decision the record does not make → hand that point to
  govern ("Point (one open decision)"). In a project set up small this is
  normal. `../govern/references/escalation.md` has the test for stopping to
  ask or going on. A rule that points to a file that does not exist is
  reported, not guessed around.
- The work is a ticket (an issue, or a row of the spec's `Plan` table) → take
  one with nothing left before it. One marked `owner` waits for the owner's go,
  whoever asked for the plan. The spec lists something this work needs under
  `Not settled` → that is the owner's question, not yours to fill in.
- The work brings in a technology the project has not used → find a source
  before writing code: an installed skill, else one found and offered, else
  the official docs for the installed version. The method, and the owner's yes
  each skill needs, are in `../govern/references/sources.md`.
- The behaviour itself is undecided (who may do it, the limit, what is
  refused) and no spec, ADR, the request or the owner in this chat states it →
  stop and offer the grill skill; a business rule guessed in code becomes the rule.

## 2. Pick the path

- **New** — a new area, page, screen, module or job that no unit holds →
  step 3.
- **Change** — anything an existing unit does differently afterwards: a
  function, field, endpoint, rule, limit, state → step 4.
- **Bug** — the unit does something its rules, tests or a spec not yet `built`
  say it should not, or something that harms a user or the data → step 5. If the same mistake
  happened before (a revert, an earlier fix of the same thing), or the code
  breaks a rule the Rules table lists as `not yet`, stop: that is the correct
  skill, which also builds the check.

One request can touch several units; take each through its own path.

**New and Change go one test at a time.** List the behaviours first: each
rule the ticket or the owner stated, with its worked examples. Then,
for one behaviour, write its test at the seam the spec names (or the one the
unit's tests already use), see it fail for the right reason (missing
behaviour, not a typo or a broken import), write only the code that passes
it, and take the next. Tests written all at once check the code you imagined,
not the code the first one taught you to write.

A test is worth keeping when:

- it goes through the unit's public entry and would survive a rewrite inside;
- its expected value comes from the spec's example, worked out
  independently of the code, so the two can disagree;
- a fake stands only at an outside edge (network, clock, another system) and
  returns what the real one returns, taken from its docs, its types or a
  recorded reply; this unit's own code runs for real.

A behaviour no test can reach is driven through the feature map
(`docs/verify/feature-map.md`) when it exists, and is otherwise named in the
report as not reachable.

## 3. New: copy, rename, make real

**Name it** with the term from `GLOSSARY.md` (or `CONTEXT.md`); otherwise
ask once if the request is ambiguous. Match the singular/plural and casing
the existing units use.

**Copy and rename.** Copy the model unit to the place Structure gives for
units. Rename every occurrence of its name — files, identifiers, routes, table
names, permission or error codes — in every case form (`Tag`, `tag`, `tags`,
`TAG`); a name with one form for singular and plural, like `staff`, keeps
identifiers apart the way the model does (`staffList`). Grep the copy for the
old name afterwards: zero hits. No model named → copy the closest existing
unit the same way and say so in the report.

**Make it real.** Replace the model's fields and behaviour with what the
request asks for, following the pattern it shows, and delete what the request
does not need. What the model already does is done the model's way. If the
model and the other units disagree, follow the model and report the
contradiction for govern. Add whatever the rules say a unit ships with
(migrations, tests, a permission, a route registration) and wire it in where
Structure says. Then step 6.

## 4. Change: follow the sibling

**Find the pattern.** Find the closest thing the unit already does (an
endpoint, field, rule) and follow its path through every layer it touches;
the change should look like its sibling. If the unit does the same thing two
ways, follow the way the ADRs or rules name; if neither does, ask which and
suggest recording the answer through govern. Nothing like it yet (the
unit's first validation, its first error) → follow the model unit and the
ADRs; with neither, it is a missing decision (step 1).

**Blast radius.** Before editing, list what the change reaches: every
caller of the function, route, field or value that moves; units that read
the same table, event or message; tests and fixtures that assert the old
behaviour; a public surface another system reads. Say which fact makes each
caller safe, and prove the doubtful ones by reading the call or running the
test. A change that breaks a public contract stops for the owner.

**Change** every place the sibling touches: code, migration, tests, error
codes, permissions, API spec, copy. Another unit is reached through the
boundary the rules name. Then step 6.

## 5. Bug: reproduce first

1. **Reproduce** before touching code: a test in the project's runner that
   fails for the reported reason, at the seam the unit's tests already use.
   When no test can reach it, use the feature map
   (`docs/verify/feature-map.md`), when it exists, to drive it and save the
   failing evidence. No reproduction → report what was tried and stop; a fix
   you cannot see fail is a guess.
2. **Find the cause**, not the line that shows it. Name the competing
   causes and rule each out with evidence (the failing test, a log, the
   data), not by reading alone. It comes and goes, it is slow, it worked in
   an earlier version, two causes are still standing, or a fix did not hold →
   follow `references/hard-bugs.md`.
3. **Fix** it as a change (step 4): the sibling pattern and the blast
   radius hold the same way. Then search the project for every other place with
   the same fault, whatever its symptom, and fix each one with its own failing
   test. One whose fix needs a decision is reported instead.
4. **Run the reproduction again**; it passes, and the tests around it still
   do. Name the mistake in one line in the commit message and the report,
   so a second occurrence can be found later by the correct skill.

## 6. Shared code and comments

Before writing a helper, component, hook or type in any path, search the
shared places Structure names for one that does it and use it, or add a
variant the way the record says. If the same code exists only inside another
unit, offer the refactor skill to move it to shared first. If the owner wants
the work now, copy once, mark the copy with a comment naming the original, and
list it in the report.

Names, types and tests say what the code does; a comment says why it must.
Picture someone next year simplifying each part you wrote: where they would
break it because the reason is nowhere in the code, put that reason beside it,
as the bare fact, and stop. What the code used to do, who asked and which
ticket are in git; a reason that needs a paragraph is an ADR. Here alone the
unit around you is no pattern: long or chatty comments in it are not copied,
and stay as they are unless your change makes one untrue.

## 7. Health

For a changed unit, say plainly if it has outgrown its shape: it holds real
business rules in a shape the record calls "lean", it talks to many other
units, or one file carries most of it. Recommend the move; the refactor skill
does it when the owner wants it.

## 8. Check

Run the project's check command; it must pass. Fix the code, never the rule:
this skill never edits `AGENTS.md`, `CLAUDE.md`, `docs/adr/` or a check
(except the Read first line for a skill the owner just accepted), and never
adds a lint suppression to get green. If a rule itself seems wrong, say so and
leave it to govern.

Then read the rules no check holds (`review` and `not yet` in the Rules table)
against the diff and say, per rule, whether the work keeps it. Close the ticket
where it lives: today's date in the `Done` column of a `Plan` table, or
`Closes #<n>` for an issue, so the merge closes it.

## 9. Review, or say why not

A review can cost several times what a tiny change did, and rarely finds more
when everything the change does has already been seen. Suppose this diff is wrong
in the way hardest to notice. It needs no review only when all three hold:

- **It stays where you looked.** Nothing outside the unit relies on what it
  changed: no caller, stored row, document or other system.
- **You saw all of it.** Every path it adds or changes, the rare ones too, had a
  test that failed first or was opened in the running app after the change. A
  green check alone is not seeing.
- **One later commit would put everything right**, the test in
  `../govern/references/escalation.md`.

Judge by these, not by the number of lines or by calling it a bug or a feature:
one line can change what is stored. One that fails, or that you cannot tell →
open the `review` skill now, before reporting the work done, committing or
opening a PR; the owner does not have to ask. The last piece of a spec is always
reviewed, since that review marks it built. Fix each `must` it finds here and
run the check again; review the fix only if the fix itself fails the three.

## Report

What was created or changed, what was wired, the check result, the verdict per
rule, every choice the record did not settle, and the review's verdict, or
`Review: skipped` with the one line that makes each of the three true.
