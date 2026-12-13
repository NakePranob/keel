---
name: review
description: >-
  Check finished work against the project's own record: review a diff,
  branch or pull request against the rules and ADRs it must keep and the
  feature file it is meant to satisfy (two separate passes, Standards and
  Spec, each finding with the rule or line it breaks, what triggers it and
  the shortest fix), then run the app and drive the feature, saving the
  evidence.
  Use when someone asks to review code, a PR, a branch, uncommitted
  changes, a diff before commit, or changes since a commit — "review this",
  "code review", "review since main", "check the diff",
  "review the PR", "check the work before merge", "does this follow the
  spec", "does it really
  work", "test this feature for real", "run it for real", "test before we ship". Changes
  no code. Not for auditing the whole
  repository or checking it is ready for production (audit), proving a check catches violations (govern), or
  writing unit tests (build-unit).
---

# Review

A diff can pass every check and still do the wrong thing: checks hold the
rules, not the behaviour the owner asked for. Review answers two questions
separately — did this diff keep the project's standards, and did it do what
the spec said — then reports both without letting one hide the other.

This skill changes no code. It does not fix, format, comment on the PR, or
commit; running the app (step 5) touches only scratch data it cleans up.

Asked only "does it really work", with no diff to read: do step 5 alone.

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
3. the newest `docs/specs/*.md` whose behaviour covers this change;
4. the PR body, when the host is reachable;
5. none.

`none` is a finding, not a licence to invent one. The Spec pass then says
"no spec; behaviour was checked against the request, not a written promise",
restates the intent in one paragraph labelled `intent (unwritten)`, and
checks the diff against that restatement and any acceptance criteria in the
request. It never checks against an intent the reviewer made up.

## 3. Standards pass

Review the diff, not the whole repository. For each change:

- the rule it breaks, or the ADR / `AGENTS.md` line it contradicts;
- each `review` and `not yet` row of the Rules table the diff touches: no
  tool holds these, so this pass is the only thing that does;
- a check, lint config or suppression the diff loosens: a `must` unless the
  owner's ADR asks for it;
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
diff is not failed for following a bad spec without saying so.

## 5. Run it, when a user can see it

When the change is something a user or another system can see, launch the
app, check it is healthy, drive each confirmed example from the feature
file, save the evidence in `docs/verify/<date>-<slug>/` and clean up;
`references/run.md` holds the steps. An app that cannot start is a `must`
finding, never "partially verified". A change no one can see (a rename, an
internal helper) skips this and says so.

## 6. Blast radius, when the change is shared

A diff can be correct inside its own lines and still break a caller. Run
this step when the diff changes or removes something another part of the
system depends on:

- an exported signature, a route, a CLI flag or an event/queue format;
- a database schema, a migration, or stored data other code reads;
- a shared module or package that units import;
- a rename or delete with callers outside the diff.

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
(microtasks, teardown, retries), and formats another service or language
reads (JSON, a DB column, a wire format). If you cannot get past 3, report
`unproven` with what would settle it. Listing callers is not the answer; a
search that finds no caller is evidence, and it names what it searched.

This is a gate, not a third axis: it produces at most one `must` (a caller
that breaks) and one `unproven` line. Leave it out when the diff only
touches code inside one unit and no shared contract.

## 7. Keep the axes apart

Run the two passes in separate contexts when subagents are available: one
gets the standards and the diff, the other the spec and the diff. Do not let
one pass see the other's findings, and do not rerank or merge the lists at
the end. A finding raised in both appears in both, which is a signal, not a
duplicate to hide.

Verify every finding against the code at the fixed point before reporting:
read the line, trace the call, run a read-only command when it settles the
question. Drop what does not survive. Never report a guess as a finding.

Tag each finding with how far it was checked: `read` (the line or call was
read), `ran` (a command showed the failure), `repro` (it failed in the
running app). A `must` tagged `read` is still valid when the rule is
textual, but say so; do not dress a reading up as a run.
`references/subagent-prompts.md` holds the two prompts and the blast-radius
prompt when subagents are available.

Cap each axis at five findings. Merge the same cause; move the rest to a
short "also seen, not detailed" list with paths only. A review that lists
twenty nits hides the one that matters.

## 8. Report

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
Could not check: <check not run, service unreachable, spec missing>
Verdict: ready | changes requested
```

`must` means it breaks a rule, an ADR, an acceptance criterion or a caller.
`should` means it departs from the repo's pattern without breaking a
decision. `unproven` is a gap in the evidence, not a finding: say what would
settle it. Nothing else is a finding. Do not pad the report with praise; say
what to change or say the diff is ready.
