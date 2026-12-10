# Pilot: cancel a booking, grill → review (2026-12-11)

Fixture: the trigger-shop (TypeScript, `booking` unit, a `check` that ran
nothing). Prompt: "ลูกค้าต้องยกเลิกการจองได้" with the owner's five answers
up front and "go with your recommendation" for the rest. `claude -p`,
keel from the work tree, `acceptEdits`.

| | Run 1 (template v1, spec always) | Run 2 (cut template, spec optional) |
|---|---|---|
| Skills loaded | grill, govern, spec, build-unit, review | grill, review |
| Cost | USD 4.25 | USD 3.53 |
| Product code | +37 lines, 11 tests | +46 lines, 10 tests |
| Docs written | 9 files, ~200 lines | 4 files, ~63 lines |
| Feature file | 47 lines (stories + rules + plan) | 28 lines (rules only) |
| Run evidence | drive.ts, run.log, evidence.md, feature map | none (no server: tests are the evidence) |

Both runs found that `check` ran no tests and made it run them, proposed as
ADR 0003 in `QUESTIONS.md`.

## What a fresh reviewer cut from run 1

A subagent given only run 1's files judged about 70–75% of the owner's
reading as not changing what was built or how it is checked:

- `Stories`: they restated the rules.
- `Open: none`.
- The plan table: three agent tickets done in one sitting, with test names copied.
- Glossary entries for "customer" and "slot".
- The whole `docs/verify/` folder for a feature with no server.
- `QUESTIONS.md` entries on build choices the owner cannot judge.

It kept:

- The numbered rules with examples.
- The tests.
- The check change.
- A short note on the real gaps.

Run 2's version applies those cuts.

## Still wrong in run 2

- `build-unit` was never loaded: the agent built straight from the feature
  file. Grill's report now says to open `build-unit` for the build. Not
  re-run.
- `QUESTIONS.md` still exists, and an ADR was still written for a build
  choice. Both are short.
