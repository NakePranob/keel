---
name: goal
description: >-
  Finish a queue of already-settled tickets sequentially in the current working
  copy until done or every remaining ticket is blocked. Use when the owner
  wants to drain a ticket queue end-to-end. Running independent tickets in
  parallel worktrees is parallel; cutting a spec into tickets is tickets.
---

# Goal

Drive a queue of settled tickets (`docs/issues/` or the tracker named in
`AGENTS.md`) to completion **sequentially in the current working copy**. Keep
no extra config or state files — progress and open questions live in the
tickets, specs, and `QUESTIONS.md`.

## 1. Gather the queue

Read the requested tickets (or open tickets in `docs/issues/`), `AGENTS.md`,
relevant specs, and `QUESTIONS.md`.

- Skip tickets already marked `Status: done`, marked `Who: owner`, or waiting
  on an unanswered decision in `QUESTIONS.md` / spec `Not settled`.
- A ticket whose behaviour is undecided goes to `grill`, not here.
- Know for each ticket what will show it is done: its rules' examples, its
  `Done when`, or what its text plainly asks for. Nothing does → it is blocked on
  that question (step 3).
- Order by `After:` dependencies. Do **not** create worktrees in `goal`.
- Two or more ready tickets with no `After:` link between them → say so in one
  line and offer `parallel` before starting. No answer, or the owner wants one
  working copy → carry on sequentially.

## 2. Run each ticket (sequential, 1 commit each)

For the next unblocked ticket:

1. Build or fix it with `build-unit`. Do **not** run `review` a second time —
   `build-unit` step 9 owns the review gate.
2. Require `build-unit` to finish with either a passing `review` verdict or a
   valid `Review: skipped` (all 3 criteria true).
3. A check that fails gets at most **2 fix cycles**. `build-unit` step 9 says
   when review stops. Missing environment (`not run (unproven)` or
   `no verify recipe`) does not re-loop review; list it under `Needs manual try:`.
4. When done: confirm that what shows it done was seen, not only that the check
   is green, and that the ticket is closed (`Status: done` in `docs/issues/`,
   `Done` date in a `Plan` table, or `Closes #<n>`), and make **one commit**
   for that ticket before starting the next.

## 3. Handle blockers

If a ticket still fails then, or hits a decision needing the owner:

1. Stash the ticket's uncommitted edits, new files included, under the ticket's
   name: the working copy is clean for later tickets and the work is kept.
2. Record `Status: blocked`, the reason and the stash's name on the ticket.
3. Put the open question in the spec's `Not settled` (when the ticket belongs
   to a spec) or `QUESTIONS.md` otherwise.
4. Pause that ticket **and** anything that depends on it, then continue with
   remaining unaffected tickets.

## 4. Report

When the queue is finished or every remaining ticket is blocked, report:

- **Done:** tickets committed (with commit ref and review verdict / skip line).
- **Needs manual try:** committed visible tickets whose `review` ended with
  `Run: not run` or `skipped` (`ready (not run)`), and what to try.
- **Blocked / Waiting:** paused tickets, dependent tickets held back, and
  where the open question lives (`Not settled` or `QUESTIONS.md`).
- **Skipped:** any `Who: owner` tickets left for the owner.
