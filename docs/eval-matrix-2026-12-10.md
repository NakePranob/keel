# Trigger matrix — 2026-12-10 (keel 2.0 `build-unit`)

Command:

```bash
python3 tools/trigger_matrix.py --fixture <scratch>/trigger-shop --runs 1 \
  --max-turns 4 --timeout 150 --workers 4 --jobs 3 \
  --skill build-unit --skill refactor --skill correct --skill spec \
  --skill verify --skill conventions
```

The 2026-12-08 fixture (`keel-pilot`) was not on this machine. `trigger-shop`
is a smaller TypeScript shop written for this run: `catalog`, `cart`,
`booking` features, `.conventions/rules.json`, two ADRs, a template, and an
`AGENTS.md` naming `build-unit`. Numbers are not comparable one-to-one with
2026-12-08.

| Skill | Passed | Total | False triggers | Misses |
|---|---:|---:|---:|---:|
| build-unit | 34 | 34 | 0 | 0 |
| spec | 14 | 14 | 0 | 0 |
| correct | 13 | 14 | 0 | 1 |
| verify | 13 | 14 | 0 | 1 |
| conventions | 11 | 14 | 1 | 2 |
| refactor | 9 | 13 | 0 | 4 |

`build-unit` keeps every add and change case, takes the first-time bug, and
stays away from a repeated mistake (`correct`) and from planning tickets
(`spec`).

Per-case re-run of the two below 80%:

- `refactor` 9/13: the four misses all name files this fixture lacks
  (`app/main/page.tsx`, `services/legacy`, an `orders` module, a failing
  boundary check); the three cases without file names pass, and no
  build-unit case fired it. Read as fixture mismatch, not a description
  regression; re-run on a fixture with those files before deciding.
- `conventions` 12/14: missed "re-prove the boundary checks" (that belongs
  to `prove` since 1.0; its description still claimed it) and fired on
  "set up prettier". The description now sends re-proving to `prove` and
  excludes formatter settings; the re-prove case is `should_trigger: false`.

After the description change (re-proving existing checks → `prove`, a new
check is built and proven here, formatter settings excluded), `conventions`
on the same fixture: 0 false triggers in 3 full passes (prettier and
re-prove stay away). Two positive cases are unstable at `--max-turns 4`:
"ทำ lint กันไม่ให้ feature import ไส้ใน… แล้วพิสูจน์" 4/5 and "starting a new
expo mobile app" 4/5 across a 3-run and a 2-run pass. Read as noise around
a working description, not a fixed miss.

## 2026-12-11: grill, govern (was conventions), spec, build-unit

Fixture: the same trigger-shop, its `AGENTS.md` guidance updated for grill
and govern. One run per case.

| Skill | Passed | False +/- |
|---|---|---|
| build-unit | 29/34 | 2/3 |
| govern | 16/16 | 0/0 |
| grill | 20/20 | 0/0 |
| spec | 15/15 | 0/0 |

The first pass had build-unit at 26/34: six new-feature requests that state
no rule ("we need a booking system", "add a shipping feature") stopped
reaching build-unit once grill existed. That is the routing the new Feature
flow asks for, so those cases are now `false` for build-unit and three of
them are `true` for grill; build-unit's description now says it takes work
whose behaviour is decided. A request that states its rule ("cancel unless
shipped; refuse with ORDER_SHIPPED") is a grill negative. The remaining
build-unit misses were not inspected case by case.

## 2026-12-11: all skills after prove → govern and verify → review

| Skill | Passed | False +/- |
|---|---|---|
| audit | 10/10 | 0/0 |
| brief | 13/14 | 0/1 |
| build-unit | 27/34 | 1/6 |
| correct | 14/14 | 0/0 |
| govern | 25/26 | 0/1 |
| grill | 20/20 | 0/0 |
| refactor | 8/13 | 0/5 |
| review | 20/23 | 0/3 |
| spec | 14/15 | 0/1 |

One run per case, before the template cut. build-unit fell from 29 to 27
and refactor stayed low; neither was inspected case by case.
