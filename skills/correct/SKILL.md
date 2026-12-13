---
name: correct
description: >-
  Turn a mistake that happened more than once into a rule the project cannot
  repeat: the same bug came back, a commit was reverted, the owner corrected
  the same thing again, or a review comment repeated. Finds the highest layer
  that can prevent it — architecture, then types, lint, test, and only last a
  written rule — fixes the existing occurrences, and proves the check bites
  on the mistake that really happened; the owner accepts the rule.
  Use for "this happened again", "we reverted this before", "the owner keeps
  fixing the same thing", "we keep fixing this", "reverted
  again", "why do we keep getting this wrong". Not for a one-off bug (build-unit),
  for a first-time convention (govern), or for restructuring code
  without a repeated mistake (refactor).
---

# Correct

A one-off bug is an accident; the same bug twice is a missing rule. The
second time is the signal: something in the project still allows the
mistake, and fixing only the instance guarantees a third. This skill finds
the cheapest layer that makes the mistake impossible or visible, records it,
and proves the new check bites on the mistake that actually happened.

## 1. Confirm it is a class, not a coincidence

Collect at least two occurrences of the same mistake, or one revert plus a
review comment naming the same cause. Acceptable evidence:

- two commits that fix the same thing;
- a commit and its revert (link both);
- two review comments on different changes with one cause;
- an incident the owner describes with a date and what broke.

If there is only one occurrence, stop: that is `build-unit`, and a rule built
on one accident is a rule nobody needed. One exception: a breach of a rule the
Rules table already lists as `not yet` (`govern` quick setup writes them) is
enough, because the owner already chose the rule; name the breach in the commit
that builds the check. Write the mistake as one sentence: "an order is deleted
when it should move to cancelled", not "cancel is broken".

Read the occurrences, not only their messages: the diff of the fix, the
revert, the code before and after. The cause is often one layer away from
where the bug showed.

## 2. Try the higher layers first

Work down this ladder and stop at the first rung that prevents the mistake.
Say in the record why every rung above it does not.

1. **Architecture** — remove the second way to do it: one owner for the
   state, internals hidden, the wrong call cannot be expressed. This is the
   cheapest fix to keep and the hardest to write; prefer it when the
   mistake was "the code reached around a boundary".
2. **Types** — make the bad state unrepresentable (`OrderId`, not `string`;
   a status union, not a free string; a branded currency). If the compiler
   refuses the old code, the bug cannot return.
3. **Lint / CI** — a check whose error names the file and the replacement.
   Use a tool the project already runs before adding one.
4. **Test** — a test at the seam that fails on the old behaviour. This
   catches recurrence but only where the test runs; it is weaker than a
   compile error and stronger than prose.
5. **A written rule** — when no type, tool or test can see it. Its row in the
   Rules table says `review`, and the review skill reads it against every diff.
   Never dress it up as a check.

A rule that only restates the bug is not a fix; the layer is what makes the
rule unnecessary next time.

## 3. See the check fail on the real mistake

Take the example from the occurrence, reduced to the smallest file that still
shows it: the actual import, the actual status write, the actual missing
filter. Do not invent a cleaner violation — the clean one may pass while the
real one does not. A wrong behaviour is shown by putting back the version of
the source file that had the mistake: a new file alone cannot make a
behaviour wrong.

Run the project's whole check against the code **before** the fix. It must
fail, and the failure must name the file and the rule. If it passes, the check
is wrong or the example is not the real mistake; fix the check, never the
example. When the code was already fixed, take the bad version from
`git show <sha>`, see it red, and put the good one back. The steps, with the
disguised and the good example, are in `../govern/references/checks.md`, "See
it fail".

## 4. Record it

Write, on the task's branch or in one PR:

- a check holds it → its message says what to do instead, a comment beside it
  names the mistake and one commit that had it, and a row the rule already had
  in the Rules table of `AGENTS.md` is deleted;
- step 2 ended at a written rule → a `review` row there, with the mistake as
  its Why;
- an ADR only when the decision is expensive to change, surprising and had a
  real alternative (`../govern/references/record.md`). It names the
  occurrences with dates, and says `Status: accepted, <who>, <date>` only from
  the owner's own answer.

The commit message lists every occurrence (commits, reverts, review comments,
with dates). Until the owner accepts the rule, the row or the ADR says
`proposed`, and the report asks for that yes; a check with neither is accepted
by merging its PR.

This is the one skill besides govern and grill that may add to the record; it may
not change an existing rule. If a CODEOWNERS or `PreToolUse` guard refuses
the edit, put the same text in a `decision` issue for the owner and say so.

## 5. Fix the occurrences and prove

Hand the existing code that still has the mistake to `refactor` (same
behaviour, new rule) or `build-unit` when behaviour must change, one spec
per rule. Then run the check once more: green on the fixed code. If another
part of the record is broken, report it instead of working around it.

## 6. Report

- the mistake class in one sentence, with every occurrence and date;
- the layer chosen and why the higher ones do not work;
- the rule, the example, and the red run before the fix (command and the
  error line);
- the occurrences fixed and the ones left, with paths;
- any lesson left as a `review` row, and why no check can see it.

Check the next review of the same area: if the owner corrects the same thing
a third time, the layer was too low. Open that as a new correction rather
than adding a second rule beside the first.
