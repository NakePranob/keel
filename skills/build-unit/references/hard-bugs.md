# Hard bugs

For a bug whose first reproduction does not settle it: it comes and goes,
it is slow rather than wrong, it only shows in one environment, it broke
somewhere between two versions, or a fix for it did not hold. An ordinary bug
stays in build-unit step 5.

## Get one command that goes red

Everything after this is easy with a command that fails on this bug and
passes without it; nothing works without one. Try, in order: a test at the
unit's seam; a request script against the running app; a CLI call compared
with a saved output; a headless browser run; a captured request or event
replayed through the code; a small harness around the one path.

It must show the symptom that was reported, not merely "an error", and give
the same answer each run. Do not form a theory from reading code before it
exists. Redact secrets from any captured request or log you show.

- **Comes and goes.** Raise the rate until it can be worked with: loop the
  trigger a hundred times, run it in parallel, narrow the timing window, fix
  the seed and the clock. Record the rate (7 of 100) before and after; "it
  passed once" proves nothing. A sleep or a retry that hides it is not a fix.
- **Slow.** Measure first: a baseline from a timing run, a profiler or a
  query plan, on data of realistic size. Change one thing, measure again, and
  report both numbers. The regression test asserts what caused it (the number
  of queries, the index used), not a wall-clock time that varies by machine.
- **Worked before.** `git bisect run <command>` between a good and a bad
  version, in a worktree outside the checkout.
- **Only there.** List what differs (data, config, versions, time zone,
  concurrency) and bring one difference at a time to where you can run it.

Then shrink it: remove inputs, steps and data one at a time while it stays
red.

## Find the cause

Write three to five causes, most likely first, each with a prediction: "if
it is X, changing Y makes it go away". Show the owner the list when they are
there; they often know which is ruled out. Test one at a time. Tag every
temporary log with one prefix (`[DEBUG-a4f2]`) so one search removes them.

## When a second fix fails

Two fixes that failed the same way usually share a belief. Stop fixing: write
down the one sentence both of them assumed, then find something you can observe
that would come out differently if it were false, and look. If it is false, start
again from what the failures have in common.

## Fix the cause, not the odds

A longer timeout, a bigger limit, a retry or a sleep moves the point where the
bug appears; it does not remove it. Test the fix with the trigger made much
worse than reported (ten times slower, ten times as many callers). If the bug
comes back, the fix only changed the odds: find the one that holds at any
speed, usually by making the check and the write one step, or by claiming
before the slow or irreversible call instead of after it.

Making the code keep a promise it already makes (one seat, one customer) is
the bug fix, not a new decision: do it, even when it touches money or adds an
internal state. Ask only about what a user would newly see or what stored data
must change, and name it. Ship a change of odds only when the real fix needs
such an answer, and say first in the report that the bug can still happen.

## Finish

Turn the shrunk case into the regression test and go back to step 5. If no
seam can show the real failure (it needs two callers, a real lock, a real
browser), say so: that is a finding about the design, reported for
`refactor` or `govern`, not a reason to write a test that cannot fail. Before
reporting: the original command passes, the tagged logs are gone, and the
commit names the cause that turned out to be true.

No reproduction after a real attempt → report what was tried, what it ruled
out and what access or data would settle it. Do not ship a guess.
