# Subagent prompts

Use these when subagents are available. Start each one with a fresh context
window: a fork that inherits this conversation carries the other passes with
it, which is what the split exists to prevent.

- **How many:** use **1 fresh subagent** (combined Standards + Bugs + Spec) for
  small, contained diffs; use **3–4 separate fresh subagents** for shared
  contracts, security, migrations, or closing a spec.
- **Second review:** inspect only the fix diff and previously open `must`
  items (1 fresh subagent), not the whole change again.
- **Dropped findings:** when verification removes a subagent finding, record
  one line in the report (`Dropped: <finding> — <evidence why>`) so nothing
  real is silently dismissed.

Paste the exact commands that fix the review point, the commit list, and the
sources that subagent needs. The subagent has no other access to them.

## Standards

```text
Review the change, not the repository.

Diff: <git diff --merge-base <sha> ...> and <git ls-files --others --exclude-standard>
Commits: <git log <sha>..HEAD --oneline>

Sources, read all that exist:
<AGENTS.md (Structure, Rules), the ADRs the diff touches, GLOSSARY.md or CONTEXT.md, the model unit>

Report, per file and hunk:
(a) a documented standard the diff breaks, citing the rule, ADR line or
    source file;
(b) a departure from the repo's own pattern, citing the sibling or
    model unit it departs from;
(c) a smell from the baseline below, named, with the hunk quoted.

Rules:
- A documented repo standard overrides the smell baseline.
- A smell is always a judgement call, never a hard violation.
- A documented exception is not a finding; a check, config or suppression
  this diff loosens is, unless the owner granted it (a reason and an end date
  on the suppression, or an ADR).
- Skip anything a check already enforces and the diff passes.
- Report only what you can point at.
```

Attach `references/smells.md` in full: the subagent cannot see it otherwise.

## Bugs

```text
Find what is wrong with this change, whatever its rules and spec say.

Diff: <same commands>
Read the code around it too: callers, callees, what it stores.

Follow each input, write and failure to where it ends, in order and out of
order, once and twice. Report each defect with the trigger, what goes wrong and
for whom, and the shortest fix. Say how far you checked it: read or ran.
```

## Spec

```text
Check the change against the written promise.

Diff: <same commands>
Spec: <path or pasted contents>
Rules and examples to hold: <numbers, or "none written">

Report:
(a) behaviour the spec asked for that is missing or partial;
(b) behaviour in the diff the spec did not ask for;
(c) behaviour that is present but differs from the spec, such as a wrong
    status code or a limit off by one;
(d) an acceptance criterion with nothing that can check it.

Quote the spec line for each finding. If the spec is wrong or contradicts an
ADR, say so as a spec finding.
```

When the spec is `none`, hand the subagent the intent restatement from step 2
instead, labelled `intent (unwritten)`, and say the check is against the
request, not a written promise.

## Blast radius, when the gate applies

```text
Name the one fact this change is safe because of, and prove it.

Change: <diff commands>
The fact: <what must stay true for the change not to break a caller>

Use the cheapest step that settles it, and say which one you stopped at:
1. you said so;
2. a real file:line;
3. you walked the failure and it cannot reach;
4. you ran a script or test against the real code;
5. you reproduced it in the running app.

Paste the command and its output for step 4 or 5. If you cannot get past 3,
write unproven and say what would settle it. Do not list callers as the
answer, and do not report a risk you did not check.
```
