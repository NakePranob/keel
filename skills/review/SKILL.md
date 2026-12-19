---
name: review
description: >-
  Review a diff, branch, pull request or uncommitted changes three ways:
  against the project's rules, against what the feature was meant to do, and
  for bugs neither mentions; then drive the feature in the running app and
  keep the evidence. Use for any code review, a check before commit, merge
  or shipping, or to find out whether a feature really works. Changes no
  code. The whole repository is audit.
---

# Review

A diff can pass every check and still do the wrong thing: checks hold the
rules, not the behaviour the owner asked for. Review answers three questions
separately: did this diff keep the project's standards, did it do what the spec
said, and is it right in itself, whatever the rules and the spec say. Each is
reported on its own, so one cannot hide another.

This skill changes no code. It does not fix, format, comment on the PR, or
commit; running the app (step 6) touches only scratch data it cleans up and
writes gitignored evidence under `docs/verify/<date>-<slug>/` (plus a row in
`docs/verify/feature-map.md` when launch steps are new). The one other record
update is a finished spec's status (step 9).

Asked only "does it really work", with no diff to read: do step 6 alone.

## 1. Fix the point

Take the review point from the request, in this order:

- a ref the user named (`main`, a tag, a commit): resolve it once to
  `<ref>@<sha>` and review that;
- no ref: the merge-base with the repository's default branch for a branch
  review, or the working tree for local changes.

Include untracked files that belong to the change. A diff with no changes
fails here: say so instead of reviewing an empty tree. If the point is a
branch, read old files with `git show <sha>:<path>`, never from the working
tree, so a later edit cannot rewrite what is being reviewed.

## 2. Find the standards

Read `AGENTS.md` (Structure, Rules, and what Read first names for this diff),
the ADRs whose file names touch the diff, `GLOSSARY.md` (or `CONTEXT.md`), the
model unit new ones are copied from, and the spec. Find the spec in this order
and stop at the first that exists:

1. an issue id in the commit subjects or bodies (`#123`, `Closes #45`),
   resolved through the tracker when reachable, or the `docs/issues/` file
   that names that id;
2. a spec path linked from the request or the branch name;
3. the `docs/specs/*.md` not yet `built` whose behaviour covers this change;
4. rules the owner confirmed in this conversation;
5. the PR body, when the host is reachable;
6. none.

A `built` spec is history, not a promise this diff must keep: what it and the
diff disagree on is a question only when no test and no later decision shows
the change was meant.

`none` is a finding, not a licence to invent one. The Spec pass then says
"no spec; behaviour was checked against the request, not a written promise",
restates the intent in one paragraph labelled `intent (unwritten)`, and
checks the diff against that restatement and any acceptance criteria in the
request. It never checks against an intent the reviewer made up.

## 3. Standards pass

Review the diff, not the whole repository. For each change:

- the rule it breaks, or the ADR / `AGENTS.md` line it contradicts;
- each `review` and `not yet` row of the Rules table the diff touches: no
  tool holds these, so this pass is the only thing that does. A `not yet` row
  the diff breaks is a finding whose next step is `correct`, which builds the
  check;
- a check, lint config or suppression the diff loosens: a `must` unless the
  owner granted it (the suppression says why and until when, or an ADR does);
- the repo's own pattern it departs from (the sibling unit, the model unit).

When no rule covers the issue, it is a judgement call, not a violation:
label it `judgement` and cite the pattern or the smell. Repo overrides win;
a documented exception is not a finding. `references/smells.md` holds the
baseline to check against when the diff shows a design problem no rule
covers: named smells, each with what it is and the shortest fix. Read it
before the pass; do not carry the whole list in this file.

Skip anything the check already enforces and the diff passes; re-reporting a
green rule wastes the review.

## 4. Spec pass

Read the spec's user-visible behaviour and acceptance criteria. For each:

- is the behaviour present in the diff, and reachable?
- is it present but different from what the spec says (a refusal that
  returns the wrong code, a limit off by one)?
- is there behaviour in the diff the spec did not ask for?
- does each acceptance criterion have something that can check it?

A spec that is itself wrong or contradicts an ADR is reported as such; the
diff is not failed for following a bad spec without saying so. So is a rule the
diff writes down a second time (`../govern/references/record.md`, "One home for
each fact").

## 5. Bugs pass

Read the changed code as the person who will be called when it breaks. Follow
each input, each write and each failure to where it ends, in order and out of
order, once and twice, and ask what would be wrong for a user, for the stored
data or for whoever relies on it. Neither the rules nor the spec has to mention
it: what nobody wrote down is exactly what this pass is for.

## 6. Run it, when a user can see it

When the change is something a user or another system can see, launch the
app, check it is healthy, drive each confirmed example from the spec,
then try to break it, put the evidence in the report and clean up;
`references/run.md` holds the steps. If the diff breaks app startup, that is a
`must` finding; if the environment lacks prerequisites (Docker, cloud OAuth,
secrets, simulator), report `not run (unproven)` and escalate to the owner
instead of looping. A change no one can see (a rename, an
internal helper) skips this and says so.

## 7. Blast radius, when the change is shared

A diff can be correct inside its own lines and still break a caller. Run this
step when anything outside the diff relies on what it changes or removes: code
that calls it, data already stored, another system that reads it.

Name the one fact the change is safe because of ("this column is only read
by the report being deleted"), and get it as far down this list as is cheap:

1. you said so;
2. a real `file:line`;
3. you walked the failure and it cannot reach;
4. you ran a script or test against the real code;
5. you reproduced it in the running app.

Paste the command and its output for step 4 or 5. Stop at 3 only when the
walk is short enough to state in one paragraph. Look where a symbol search
stops: the library's source at its pinned version, when the code runs
(microtasks, teardown, retries), previously deployed app versions / existing
stored rows, and formats another service or language reads (JSON, a DB column,
a wire format). If you cannot get past 3, report
`unproven` with what would settle it. Listing callers is not the answer; a
search that finds no caller is evidence, and it names what it searched.

This is a gate, not another pass: each caller that breaks is a `must`, and what
you could not prove is one `unproven` line.

## 8. Keep the passes apart

Run the passes in separate contexts when subagents are available: one gets the
standards and the diff, one the spec and the diff, one the diff and the code
around it. Keep each list as its pass wrote it. A finding raised in two lists
stays in both: that is a signal.

Verify every finding against the code at the fixed point before reporting:
read the line, trace the call, run a read-only command when it settles the
question. Drop what does not survive. Never report a guess as a finding.

Tag each finding with how far it was checked: `read` (the line or call was
read), `ran` (a command showed the failure), `repro` (it failed in the
running app). A `must` tagged `read` is still valid when the rule is
textual, but say so; do not dress a reading up as a run.
`references/subagent-prompts.md` holds the prompts.

Report every finding that survives, worst first, one entry per cause: two
causes on one line are two findings. The order and the `must` / `should` split
are what keep a long review readable.

## 9. Report

```text
Reviewed: <ref>@<sha> (untracked: <n> files)
Spec: <path> | intent (unwritten) | none
Blast radius: not needed | <the fact> [ran] | unproven: <what settles it>
Run: skipped (<why>) | <launch command> — Rule 1 pass | fail | not run …, evidence docs/verify/<date>-<slug>/
Standards
- must: <file:line> [read|ran|repro] — <rule or judgement>: <trigger> → <shortest fix>
- should: …
Spec
- must: <file:line> [read|ran|repro] — <behaviour / AC>: <trigger> → <shortest fix>
- should: …
Bugs
- must: <file:line> [read|ran|repro] — <what goes wrong, for whom>: <trigger> → <shortest fix>
- should: …
Could not check: <check not run, service unreachable, spec missing>
Verdict: ready | changes requested
```

`must` means it breaks a rule, an ADR, an acceptance criterion or a caller, or
harms a user, the data or the security of the system. `should` is worth fixing
but harms nobody yet. `unproven` is a gap in the evidence: say what would
settle it. The report says what to change, or that the diff is ready.

**Close the spec** when the verdict is `ready`, every one of its rules is built
and verified together (not only the final ticket's diff),
no other ticket is open, and the reviewed code is what is checked out: set its status
to `built (<YYYY-MM-DD>)`, and delete its `Plan` table if it has one. Its rules
stay as the record of what was decided. Anything still under `Not settled` goes
to the owner first. Reviewing somebody else's branch → write nothing, and say in
the report that the spec is ready to close.
