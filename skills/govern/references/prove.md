# Prove

The mechanics behind govern step 6 and "Re-prove". A check nobody has seen
fail may be checking nothing. Proving a rule means planting the mistake it
exists for in a scratch copy, running the project's own check, and seeing
the rule id and the offending file come back. Then the result is sealed so
that dropping, weakening or quietly editing the rule shows up in review.

## 1. Read what is being proven

Read `.conventions/rules.json` (`check`, `timeout`, `rules`, `templates`,
`units`) and `.conventions/coverage.json` when it exists. Read the ADRs the
rules name when a failure is not obvious. Do not edit rules, probes or
`AGENTS.md` here: a wrong rule is changed through Revise in govern's SKILL.md.

No `.conventions/` → say so and stop. There is nothing to prove.

## 2. Run it

```bash
python3 <govern-dir>/scripts/prove.py --root .
```

`<govern-dir>` is the folder holding govern's SKILL.md (`${CLAUDE_SKILL_DIR}` in
Claude Code). To prove one rule while iterating:

```bash
python3 <govern-dir>/scripts/prove.py --root . --rule <rule-id>
```

The script copies the project to scratch and, for every enforced rule:

- the clean tree passes;
- each `violation` file makes the check fail, naming the rule id and the
  file;
- each `legal` file passes, which shows the check runs at all;
- every template is copied to its `sample` path, renamed, and checked.

It writes `.conventions/coverage.json`: each rule's result, a seal of each
enforced rule's text, check, enforcer config, probes, exceptions, `covers` and
`units`, and a hash of each candidate or off rule's decision (status, reason,
revisit, question), so both `--verify` modes see the same edits.

Before proving, follow the project's "Run locally" line once when it has one:
start it, sign in the local way, call one route of the template's sample.
Every check can pass on a project nobody can start. When it cannot be started
here, say so in the report and leave that gap as a question in `QUESTIONS.md`. Showing that
a feature works at runtime is `review`'s job, not this one.

## 3. Read failures correctly

- **A violation passed the check** → the check is wrong, not the probe. Fix
  the check, then run again. Never weaken a probe to make it pass.
- **A legal file was refused** → the check rejects something the decision
  allows. Fix the check.
- **The clean tree fails** → the project is already violating a rule. That
  is a finding for refactor or the owner, not something to hide by editing
  the rule.
- **A rule has no exam** → it is `candidate` (with `proposed` when it is a
  question) or `off` with a reason; if no tool can see it, it is not a
  rule but a `Not checked:` line in its ADR. Decide it with the owner; never invent
  probes to get green.
- **A rule fails for a broken record** (missing or unaccepted ADR, a path
  that matches nothing) → fix the record with the exact message in hand.

Only one rule is fixed at a time: a run with several new failures has several
causes, and fixing them together turns into guessing.

## 4. Seal and verify

A normal run seals `coverage.json`. CI runs two jobs:

```bash
python3 .conventions/prove.py --verify --root .          # every push: seconds
python3 .conventions/prove.py --verify --full --root .   # nightly, and when .conventions/ or a linter version changes
```

`--verify` compares the seals with the record and runs no check: it fails
when a rule was added, dropped, enforced or turned off, or its text, check,
enforcer config, probes, exceptions, `covers` or `units` changed since the
seal (it prints the `--rule` commands that re-seal), and on an accepted ADR
with no `Decided-by:` and hidden characters in the files agents read. An
expired exception or a `revisit` date past prints `WARN` and passes: a
calendar day never turns CI red. `--full`
also re-plants every probe, which is the only way to see a rule that
stopped biting after a tool upgrade; it costs one full check per probe.

Show the seal working once when asked: edit a copy of `coverage.json`, run
`--verify`, see it fail, then restore. The point is that the diff shows the
change, not that the file is secret.

Copy the script into the project (for example `.conventions/prove.py`) and
run it from there in CI, so the project does not depend on a plugin path. A
copy that is older than the skill's script says so; replace it and run once
to re-seal.

## 5. Re-prove when the ground moves

Run the whole set again after: a tool or linter upgrade, a unit rename, a
template change, an exception removed, or a change to `units.at`. A path
that matches nothing silently empties a rule; `--verify` reports it, but only
a full run proves the new tree.

## 6. Report

For each rule: id, what it caught (probe file and the error line), or the
reason it was not proven. Then the seal result, the rules still waiting for a
decision, and anything that needs the owner (a CI change, a copied script,
an expired exception). Do not report "all good" without the rule-by-rule
lines.
