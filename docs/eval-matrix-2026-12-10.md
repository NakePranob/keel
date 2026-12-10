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
