Labels: build
Status: done

# Trim `conventions` and three descriptions

**What was done:** `conventions` went from 477 to 308 lines. Step 5 moved to
`skills/conventions/references/checks.md` (enforcer ladder, hooks, covers,
probe files, templates); "Deciding one point" moved to
`references/deciding.md`; the duplicated grilling rules in step 3 collapsed
to a pointer at `references/grilling.md`. Descriptions shortened:
`conventions` 1176 -> 983 chars (the `Works for any language...` sentence
was restored after a trigger miss), `change-unit` 1218 -> 951,
`refactor` 1160 -> 977.

**Done when:**
- [x] `conventions` body under 350 lines (308), no content lost (moved, not cut)
- [x] every `references/...` path in the skill resolves
- [x] `test_prove.py`, `test_scan.py`, `stale-claims.py` pass
- [x] `claude plugin validate . --strict` passes
- [x] trigger eval for the three changed skills is at or above baseline
- [x] no behaviour change in the steps that stayed

## Second pass — 2026-12-08

Still hard to use at 308 lines, so the body became a session guide, not a
specification:

- 308 → 167 lines (8.5KB): a "Start here" table for the five situations,
  one Setup path with seven short steps, then Revise / Point / Resume.
- ADR, `rules.json`, `AGENTS.md`, read-first, CODEOWNERS and monorepo detail
  moved to `references/record.md`.
- Conditions collapsed into eight "Rules of thumb" and a six-item "Done
  when" checklist; duplicated grilling prose removed.
- `tools/skill-size.py` + CI step: any SKILL.md over 20KB fails, over 12KB
  warns, so the body cannot silently grow back. References have no limit.

Checks: `skill-size.py` all bodies under 20KB (largest is `audit` 12.5KB,
warn only); `conventions` trigger 14/14 (baseline 14/14); `stale-claims.py`
no stale claims; `claude plugin validate . --strict` passed.
