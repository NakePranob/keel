---
name: correct
description: >-
  Turn a mistake that happened more than once into a rule the project cannot
  repeat: the same bug came back, a commit was reverted, the owner corrected
  the same thing again, or a review comment repeated. Finds the highest layer
  that can prevent it — architecture, then types, lint, test, and only last a
  rule with a probe — fixes the existing occurrences, and proves the check
  bites; the owner's yes on the ADR is what makes it enforced.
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

If there is only one occurrence, stop: that is `build-unit`, and a rule
built on one accident is a rule nobody needed. One exception: a breach of a
rule the record already holds unchecked (`candidate`, as `govern` quick
setup writes them) is enough, because the owner already chose the rule;
write the breach into its ADR. Write the mistake as one
sentence: "an order is deleted when it should move to cancelled", not
"cancel is broken".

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
5. **Rule + probe only** — when no type, test or tool can see it (a naming
   or ordering convention). Add the rule with a probe from the real
   mistake, and say why the rungs above do not work.
6. **Prose** — when even a probe cannot see it. Then there is no rule: the
   ADR gets a `Not checked:` line, which review reads against every diff
   that touches it. Never dress prose as an
   enforced check.

A rule that only restates the bug is not a fix; the layer is what makes the
rule unnecessary next time.

## 3. Build the exam from the real mistake

Write the probe from the occurrence, reduced to the smallest file that still
shows it: the actual import, the actual status write, the actual missing
filter. Do not invent a cleaner violation — the clean one may pass while the
real one does not. A behavioural rule's probe **replaces the source file**
with the version that had the mistake: a new file alone cannot make a
behaviour wrong, and a test that names the rule id plus the file is what
lets the prove script see it was caught.

Run it against the code **before** the fix. It must fail, and the failure
must name the rule id and the file. If it passes, the check is wrong or the
probe is not the real mistake; fix the check, never the probe. When the code
was already fixed by a revert, use `git show <sha>` of the bad commit in
scratch to show the probe red before the fix.

## 4. Record it

Write, on the task's branch or in one PR:

- a new ADR in `docs/adr/` with the decision, `Decided-by:` only from the
  owner's own answer, and `Rules: <id>`;
- the ADR names the real occurrences (commits, reverts, review comments,
  with dates); the `rules.json` entry is `enforced` once the owner has
  accepted that ADR, `candidate` until then, with the probe (no entry when
  step 2 ended at prose);
- the `AGENTS.md` line only when an agent must read something new.

This is the one skill besides govern and grill that may add to the record; it may
not change an existing rule. If a CODEOWNERS or `PreToolUse` guard refuses
the edit, put the same text in a `decision` issue for the owner and say so.

## 5. Fix the occurrences and prove

Hand the existing code that still has the mistake to `refactor` (same
behaviour, new rule) or `build-unit` when behaviour must change, one spec
per rule. Then run:

```bash
python3 .conventions/prove.py --root .   # or <govern-dir>/scripts/prove.py
```

The new rule is caught and the old rules still pass. It is sealed as
enforced only once the owner has accepted its ADR (`Decided-by:` from their
own answer); until then it stays `candidate`, its probe proven, and the
report asks for that yes. Run `--verify` to confirm. If the rule cannot be sealed
because another record item is broken, report that item instead of sealing
around it.

## 6. Report

- the mistake class in one sentence, with every occurrence and date;
- the layer chosen and why the higher ones do not work;
- the rule id, the probe, and the red run before the fix (command and the
  error line);
- the seal result;
- the occurrences fixed and the ones left, with paths;
- any lesson left as a `Not checked:` line, and why no check can see it.

Check the next review of the same area: if the owner corrects the same thing
a third time, the layer was too low. Open that as a new correction rather
than adding a second rule beside the first.
