# Pilot — `correct` on a real revert, 2026-12-09

Fixture: a copy of `keel-pilot` in a temp directory (the original was not
modified). It already had a `.conventions/` record, one unit (`catalog`) and
a passing `npm run check`.

## The mistake, made real

| Commit | What it did |
|---|---|
| `2e10741` | added `adjustStock` with no clamp |
| `7ca3e12` | fix: refuse an adjustment below zero, plus a test |
| `3584011` | revert of `7ca3e12` — the bug came back, tests green again |

That is the evidence `correct` asks for: a fix and its revert.

## What ran

| Step | Result |
|---|---|
| Confirm the class | one sentence: "stock goes below zero because `adjustStock` clamps nothing"; two commits cited |
| Pick the layer | test (rung 4). TypeScript cannot express a non-negative number; a lint rule would be a text match; the seam test is the highest rung that sees it |
| Build the probe | the pre-fix `domain.ts` itself, not a cleaned-up version |
| Run it red | yes — the test failed naming `stock-non-negative` and `src/units/catalog/domain.ts` |
| Record | ADR `0004-stock-non-negative.md`, `rules.json` entry with both commits as evidence |
| Fix and prove | clamp re-applied, `prove.py --rule stock-non-negative` → caught; full prove → caught; `--verify` exit 0; `npm run check` exit 0 |

## Numbers

- 2 occurrences (fix + revert), 1 rule, 1 probe, 1 legal example
- 0 owner questions: the record and the revert decided everything
- 1 rework inside the pilot: the first test asserted the error's message
  instead of its `code`, so it failed for the wrong reason. Fixed before the
  probe was accepted.
- Existing rules unaffected: 5 layout rules caught, `money-integer` prose,
  `no-hard-delete` deferred, `auth` open, `no-raw-clock` candidate

## What the pilot found in the skill

A behavioural probe **replaces a source file**; adding a new file cannot make
a behaviour wrong. `correct` step 3 said "the smallest file that still shows
it" but not that the file replaces the real one, so the first attempt was a
new test file that proved nothing. One sentence was added to step 3.

## Limits

- The agent followed `SKILL.md` by hand; this is a procedure pilot, not a
  `claude plugin eval` case (the CLI here is 2.1.212, eval needs 2.1.269+).
- One stack (Node/TS) and one seam (a unit test). A rule whose mistake shows
  only at runtime was not exercised.
