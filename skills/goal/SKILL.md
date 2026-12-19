---
name: goal
description: >-
  Work through a queue of already-settled tickets until the queue is done or
  every remaining ticket is blocked, following keel's flow (build-unit then
  review per ticket). Decides whether to run tickets sequentially or borrow
  parallel ideas for independent tickets, using git worktrees only when running
  in parallel.
---

# Goal

Drive a queue of settled tickets (`docs/issues/` or wherever `AGENTS.md` keeps
work) to completion using keel's existing flow: `build-unit` → `review` per
ticket. Keep no extra config or state files — progress and open questions live
in the tickets and `QUESTIONS.md`.

## 1. Gather the queue

Read the requested tickets (or the open queue in `docs/issues/`), `AGENTS.md`,
and `QUESTIONS.md`.

- Skip tickets that are already done or already waiting on an unanswered owner
  decision in `QUESTIONS.md`.
- Note which tickets depend on which. A ticket that still needs undecided
  behaviour goes to `grill`, not here.

## 2. Choose how to run

Decide on your own based on dependencies and collisions:

- **Dependent or colliding tickets** → run sequentially in the current working
  copy. Do not create a worktree for sequential work.
- **Independent, non-colliding tickets** → you may borrow `parallel` and run
  them concurrently (one agent per ticket). Create a git worktree per
  concurrent ticket **only** when running in parallel, and check free memory
  and disk first as `parallel` does.

## 3. Run each ticket

For every ticket in the run:

1. Build or fix it using `build-unit`.
2. Immediately run `review` on that ticket's changes.
3. Fix any issues `review` finds and re-check until it passes.

A ticket is **done** only after `review` passes. Do not start any ticket that
depends on it before then.

## 4. Handle blockers

If a ticket cannot finish (repeatedly failing tests, unresolved `review`
findings, or a decision that needs the owner):

1. Record the blocked status and reason on the ticket.
2. Write the open question to `QUESTIONS.md`.
3. Pause that ticket **and** anything that depends on it.
4. Keep working through every remaining unaffected ticket.

## 5. Report

When the queue is finished or every remaining ticket is blocked, report in one
concise summary:

- **Done:** tickets that passed `review` (and note any finished worktrees to
  clean up with `tidy`).
- **Blocked / Waiting:** tickets paused, what each waits on, and the link to
  `QUESTIONS.md`.
