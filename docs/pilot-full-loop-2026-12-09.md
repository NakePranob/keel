# Pilot — the whole loop, 2026-12-09

Two sessions plus this one, all on copies of `keel-pilot` (the original was
never modified). Together they cover every skill except the rename, which is
declined.

## What ran

| Step | Skill | Where | Result |
|---|---|---|---|
| Shape | existing `.conventions/` | `pilot-1.0` | read only, 0 new questions |
| Spec | `spec` | `pilot-1.0` | 2 tickets, 1 seam, 0 owner questions |
| Build | `change-unit` | `pilot-1.0` | `adjustStock` + route, 3 tests |
| Check | project `check` | `pilot-1.0` | exit 0 |
| Prove | `prove` | `pilot-1.0` | all enforced rules caught, `--verify` 0 |
| Verify | `verify` | `pilot-1.0` | 5/5 AC driven, evidence saved |
| Review | `review` | `pilot-1.0` | 0 must, 1 should, verdict ready |
| Correct | `correct` | `pilot-correct` | rule from a real fix+revert, probe red before the fix |
| Audit | `audit` | this run | 2 issues (1 refactor, 1 backlog), 0 owner questions |
| Brief | `brief` | this run | one page, every line points at a file or rule id |

## Audit, this run

Pinned `HEAD@df252e8`, clean tree. Check 0, `prove` caught every enforced
rule, `--verify` 0. `gh` has no remote, so visibility is unknown and counts
as public — the branch the skill calls out. `scan.py` found 3 unused exports
and 1 unused file; the first became a refactor issue, the second a backlog
line because it is the wiring entry point, not dead code. Record counts:
enforced 5, candidate 1, deferred 1, proseOnly 1, open 1.

## Brief, this run

The page named the startable ticket, all open questions, the two revisit
dates inside 60 days, the last audit, the uncommitted files, and the
`--verify` result. No prose summaries.

## Numbers across the loop

- 0 owner questions in shape, spec, verify, audit, brief
- 2 tickets, 1 seam, 1 should-fix finding, 1 rework (the `correct` test
  asserted the error's message instead of its `code`)
- 2 audit issues, 1 report, 1 brief page
- rules: 1 added from a real revert; 5 enforced total

## What the loop found

1. **`correct` step 3** did not say a behavioural probe replaces the source
   file. Found and fixed during the pilot; recorded as
   `docs/issues/2026-12-09-correct-probe-replaces-source.md`.
2. **The brief I first wrote missed Q3.** The skill says to list what waits
   for the owner; I read only the first two questions. Self-caught before
   handing it over; no skill change, but a reader should list every question,
   not the first page.
3. **Audit's `gh`-unknown branch works**: no remote did not block the run and
   did not produce a false security claim.

## Limits

- One stack (Node/TS) and one small repo; the fixture has one unit, so
  `unit-shape`, duplicates and hotspots were barely exercised.
- `review` produced zero `must` findings, so its blast-radius gate was not
  stressed.
- Audit found no security issue, so the private routing was not exercised
  end to end.
- The agent followed each `SKILL.md` by hand: a procedure pilot, not
  `claude plugin eval` (the CLI here is 2.1.212; eval needs 2.1.269+).
