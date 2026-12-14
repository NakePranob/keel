---
name: verify-<project>
description: >-
  Run this project locally and drive a feature end to end. Use for "does it
  work", "verify <feature>", "run the app and check", or before a release.
---

# Verify <project>

The specifics for this project. The method (what counts as evidence, what to
clean up) is the `review` skill (`references/run.md`); this file holds the commands.

## Launch

```bash
<command>          # e.g. npm run dev, docker compose up -d
```

URL / port: `<http://localhost:...>`
Data: `<scratch db, seed script, fixtures>`

## Doctor

- [ ] health endpoint / port answers
- [ ] migrations applied (`<command>`)
- [ ] required env vars: `<NAMES only>`
- [ ] local sign-in works (`<account or command>`)

## Drive

| Feature | Seam | Steps | Known-good evidence |
|---|---|---|---|
| <name> | `<route / use case / screen>` | 1. … 2. … | `docs/verify/<date>-<slug>/` |

## Evidence

Write to `docs/verify/<YYYY-MM-DD>-<slug>/`: only what a line in the
report cannot hold: screenshots, response bodies. The report has one line per
acceptance criterion. Never commit a run log. Remove secrets and personal data.

## Cleanup

- [ ] stop `<process/compose service>`
- [ ] remove `<scratch data / volume>`
- [ ] restore `<files changed for the test>`
- [ ] confirm the port is free

## Feature map

Keep `docs/verify/feature-map.md` beside this skill; add a row whenever a
feature's launch or drive path changes.
