---
name: brief
description: >-
  Write the one page the next session needs: what is open, what expires soon,
  what the last audit found, which tickets are startable, which units changed
  recently, and whether the rules are still proven. Every line points at a
  file, a rule id or a ticket. Use when someone asks to catch up, hand off,
  start a fresh session, or decide what to do next — "brief me", "catch me
  up", "handoff", "what should I do next", "สรุปสถานะ", "ส่งงานต่อ",
  "เริ่ม session ใหม่", "งานค้างอะไรบ้าง". Read-only; changes nothing.
---

# Brief

A new session starts blind: it does not know which decision is still open,
which exception expires this month, or which ticket is actually startable.
It then re-reads the whole repository or asks the owner to repeat himself.
This skill writes the page that prevents both.

Read-only. It does not update the record, close tickets or run the project.

## 1. Read the state

Keep to files, not a code tour; a brief takes about a minute.

- `.conventions/rules.json` and `coverage.json`: counts by status
  (enforced, candidate, off), every `revisit` or `expires` date within 60
  days or already past (prove.py prints those as `WARN`), and proposed rules.
- `.conventions/interview.md` and `QUESTIONS.md`: what still waits for the
  owner.
- `docs/issues/*.md`: `Status: open`, and which blockers are still open.
- `docs/specs/`: the newest feature file, and the first ticket in its
  `Plan` table whose `After` tickets are done.
- `docs/audit/`: the last run's date and its one-line result.
- `AGENTS.md` and `GLOSSARY.md`: paths only, to point the reader.
- `git log --oneline -10` and `git status --short`: what changed and what is
  uncommitted.

Run `python3 .conventions/prove.py --verify --root .` (or govern's
`scripts/prove.py` when the project has no copy): it compares seals only and
takes seconds; its result is the seal status. Do not run the project's
full check here; it is slow and belongs to the working skill.

## 2. Write the page

Use exactly these headings, in this order. Omit a heading with nothing under
it rather than writing "none" five times.

```text
# Brief — <date>

## Start here
- <the one next action> (ticket/rule path)

## Open decisions
- Q<n>: <question> — QUESTIONS.md | rule `<id>` (proposed)

## Due soon
- `<rule id>` exception expires <date> — <path>
- `<rule id>` revisit <date> — <file>

## Last audit
- <date>: <n> issues, <n> open — docs/audit/<file>

## Startable tickets
- `<ticket id>` <one line> — docs/issues/<file> (blocked by: none)

## Recently changed
- <unit/path> — <last commit subject> (<sha>)

## Uncommitted
- <path> (n files)

## Proof
- prove --verify: pass | fail (<rule id>: <message>)
```

Every line names the file, rule id or ticket it came from. No paragraph
summaries, no "the project is in good shape": a reader must be able to open
the source of each claim.

## 3. Check it

- One action under **Start here**, not a list.
- Every due date is a real date within the window; a missing date is a
  finding, not a blank.
- Tickets listed as startable have all their blockers closed.
- A `fail` from `--verify` is the first line of the brief, not a footnote.
- Nothing in the page is inferred from memory; if a file was missing, say
  which path was missing.
