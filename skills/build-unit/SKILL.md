---
name: build-unit
description: >-
  Use BEFORE writing or editing any code when asked to add a feature, module,
  page, endpoint or job, change behaviour, fix a bug, or make something
  faster or lighter. Builds one failing test at a time in the shape the
  project recorded, and stops to offer govern when a new unit has no recorded
  shape. Undecided rules go to grill; restructuring to refactor; repeated
  mistakes to correct.
---

# Build a unit

**Gate, before writing anything:** a new unit needs a recorded Structure (a
model unit or layout rule in `AGENTS.md`) for the part of the project it goes
in. A new app, package or stack has none, however much is recorded for the
rest. Two siblings built two different ways is not a Structure. None recorded →
stop, say so in one line, and offer `govern`; write no file, and do not pick a
sibling's layout yourself.

**Second gate:** behaviour the request leaves open (who is told or allowed,
when, limits, refusals, what happens on failure) and no spec or ticket settles
it → list the open points in one message and offer `grill`; write no file and
do not choose the rules yourself, even if the request says "build it". A spec
or ticket that settles them, or a request that states them, passes. Only then
read on.

Copy the model unit (or sibling pattern in an existing unit) so new code looks
like the project. Path: read the record → pick the path → build → check.

## 1. Read the record

Read `AGENTS.md` (root and parent folders: Structure, Rules, Read first),
relevant ADRs (`ls docs/adr`), `QUESTIONS.md`, `GLOSSARY.md` (or `CONTEXT.md`),
and the covering spec or ticket. A `built` spec is history; code and tests win
where they differ. Structure names the **model unit**; for an existing unit,
read the whole unit. A request crossing an ADR follows the ADR.

- No Structure for this part and a new unit → stop and offer `govern`. For an
  existing unit, follow its own pattern and note that nothing records it.
- Undecided build point → hand that one point to `govern` ("Point"); use
  `../govern/references/escalation.md` to decide whether to stop or proceed.
  Report broken rule links instead of guessing.
- Ticket (issue or `Plan` row) → pick one with nothing left before it. Skip
  `owner` tickets until the owner says go, and never fill in spec `Not settled`
  items.
- About to write by hand, or add a library for, a job other units will need too
  → a build point as well: `../govern/references/choosing-tools.md`.
- New technology → find a source first (installed skill, offered skill, or
  official docs): `../govern/references/sources.md`.
- Undecided behaviour (who, limits, refusals) → stop and offer `grill`.

## 2. Pick the path

- **New** — new area/page/module/job → step 3.
- **Change** — existing unit behaves differently → step 4.
- **Faster or lighter** — same behaviour, less time or space → step 4, with
  the measurement below as its failing test.
- **Bug** — violates rules, tests, or non-`built` spec, or harms users/data →
  step 5. Repeat of an earlier bug or broken `not yet` rule → `correct` instead.

**Say when it is done, before the first edit**, in a line or two to the owner:
what will be true and for whom, and what will show it. Take it from the spec,
ticket or request; none says → state yours and go on, it is not a question. A
wish with a size ("faster", "smaller") is measured first, and the same
measurement afterwards is what shows it.

**New and Change go one test at a time.** List each confirmed behaviour and
example first. For one behaviour at a time: write its test at the spec/unit
seam, see it fail for the missing behaviour, write minimal passing code, and
repeat. A test worth keeping:

- enters through the unit's public boundary;
- derives expected values from the spec example, independently of the code;
- fakes only external edges (network, clock, other systems), never this unit.

Unreachable behaviours are driven via `docs/verify/feature-map.md` if present,
else noted in the report.

## 3. New: copy, rename, make real

**Name it** with the glossary term (ask once if ambiguous), matching existing
casing and singular/plural style.

**Copy and rename.** Copy the model unit into the units folder and rename every
occurrence in all case forms (`Tag`, `tag`, `tags`, `TAG`); then run
`python3 scripts/old_name.py <old-name>` until it prints `no hits`. No model named (and no `do NOT copy legacy` note) → copy the
closest existing unit and say so in the report.

**Make it real.** Replace fields and behaviour, delete unused parts, and follow
the model if it disagrees with other units (report contradiction for `govern`).
Include required files (migrations, tests, permissions, routes), wire in where
Structure says, then go to step 6.

## 4. Change: follow the sibling

**Find the pattern.** Match the closest sibling in the unit through every layer.
Two ways in the unit → follow ADRs/Rules (else ask and suggest `govern`). No
sibling → follow the model unit and ADRs.

**Blast radius.** List callers, shared tables/events/messages, tests, and
external contracts affected. State why each stays safe; prove doubtful ones by
reading or running tests. Stop for the owner if a public contract breaks.

**Change** every place the sibling touches (code, migration, tests, errors,
permissions, API spec, copy). Reach other units only through allowed
boundaries. Then step 6.

## 5. Bug: reproduce first

1. **Reproduce** with a failing test at the unit's seam before editing (or via
   `docs/verify/feature-map.md` with saved evidence). No reproduction → report
   and stop.
2. **Find the cause** by ruling out competing causes with evidence. Hard bugs
   (flaky, slow, regression, failed fix) → `references/hard-bugs.md`.
3. **Fix** as a change (step 4). Search for the same fault elsewhere and fix
   each with a failing test (under `parallel`, report faults outside your brief
   instead of editing them). Escalate fixes needing a decision.
4. **Re-run** the reproduction and surrounding tests. Name the mistake in one
   line of the commit message and report so `correct` can spot repeats.

## 6. Shared code and comments

Search Structure's shared folders before writing a helper, component, hook, or
type. If it lives only inside another unit, offer `refactor` to extract it; if
needed now, copy once with a comment pointing to the original and report it.

Comments state **why**, never what. Explain only non-obvious invariants a
future reader would break; delete/fix stale comments you invalidate, and do not
copy chatty existing comments.

## 7. Health

Flag plainly if a changed unit outgrew its shape (business rules in a "lean"
unit, excessive coupling, oversized file) and suggest `refactor`.

## 8. Check

Run the project's check command; it must pass. Fix code, never rules: do not
edit `AGENTS.md`, `CLAUDE.md`, `docs/adr/`, or checks (except the Read first
line for a newly accepted skill), and add no lint suppressions. If a rule seems
wrong, flag it for `govern`.

Check `review` and `not yet` rules against the diff. Close the ticket where it
lives: `Status: open` → `Status: done` in `docs/issues/*.md`, today's date in
`Plan`'s `Done` column, or `Closes #<n>` for host issues (under `parallel`,
report closure instead of editing shared index files).

## 9. Review, or say why not

Skip `review` **only** when all three hold:

- **Contained:** nothing outside the unit relies on what changed (no callers,
  stored rows, docs, or other systems).
- **Seen:** every added/changed path failed first in a test or was driven in the
  running app after the change.
- **Reversible:** one later commit, no larger than this one, puts everything right
  (`../govern/references/escalation.md`).

If any fails or is uncertain → run `review` now (before reporting done,
committing, or opening a PR). The last piece of a spec is always reviewed. Fix
every `must` and re-run the check; re-review the fix only if the fix fails the
three criteria, and once. A `must` still open after that second review → stop,
commit nothing, and give the owner what is left: another round rarely settles
what two did not.

## Report

Whether what you said would show it done was seen, and where. What changed,
what was wired, check result, verdict per rule, unsettled choices,
and either the `review` verdict or `Review: skipped` with the 3 one-line proofs.
