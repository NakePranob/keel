# Pilot — full loop on `keel-pilot`, 2026-12-08

Fixture: a copy of `/Users/onphaeng/OpenBot/Projects/keel-pilot` in a temp
directory (the original was not modified). The project already had a
`.conventions/` record and one real unit (`catalog`), so "shape" was the
existing record, not a new interview.

## What ran

| Step | Skill | Result |
|---|---|---|
| Shape | existing `.conventions/` | read only; no new questions |
| Spec | `spec` | `docs/specs/2026-12-08-stock-adjust.md`: 2 tickets, 1 seam (route handler), 0 owner questions |
| Build | `change-unit` | `adjustStock` in the catalog domain, route `POST /products/:id/stock`, 3 tests |
| Check | project `npm run check` | exit 0 |
| Prove | `prove` | all enforced rules caught; `--verify` exit 0 |
| Verify | `verify` | 5/5 acceptance criteria driven through `listRoutes()`; evidence in `docs/verify/2026-12-08-stock-adjust/` |
| Review | `review` | 0 must, 1 should, verdict ready |

**Numbers:** 0 owner questions, 2 tickets, 0 rework, 1 should-fix finding
(no test pins that an archived product stays archived after an adjustment).
The finding was not fixed: the review skill is read-only, and the pilot's
task did not include the archive interaction.

## Evidence

```text
$ npm run check
check: ok                      exit 0

$ prove.py --root . --verify
known-places: caught
unit-shape: caught
shared-no-unit-import: caught
public-surface: caught
no-cycles: caught
template standard-unit: pass
clean tree: pass               exit 0

$ node --experimental-strip-types drive-stock.mjs
created 10 → +5 15 → -20 stock_below_zero/400, stock still 15
unknown id product_not_found/404, fractional invalid_stock/400   exit 0
```

## What this pilot does not prove

- `correct` was not run: the pilot produced no repeated mistake, and
  inventing one would test the skill, not the loop. `audit` and `brief` were
  not run either (the fixture is one unit).
- The loop was executed by the agent following the files, not by a separate
  model session through `claude plugin eval`; no behavioural eval case exists
  for `spec`, `review`, `verify` or `correct` yet.
- `verify` drove the route handler in-process, not a running HTTP server:
  the project has no server entry point. That is a real gap for the project,
  recorded here rather than hidden.
- One repo copy, one feature; the numbers are not a benchmark.

## What changed because of the pilot

- `change-unit` got an explicit blast-radius step; the pilot needed it for
  the route's body contract.
- `spec` got the generic "plan this feature / what are the steps" triggers
  after the matrix missed them.
- No SKILL.md was edited during the loop to make a step pass.
