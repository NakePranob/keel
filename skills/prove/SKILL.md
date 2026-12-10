---
name: prove
description: >-
  Prove that a project's convention checks actually catch what they claim:
  plant each rule's violation in a scratch copy, run the project's check, and
  show the rule id and file it caught, then seal the results so a later edit
  to a rule, its probes or its check cannot go unnoticed. Re-prove after a
  tool upgrade, after units were renamed, or when someone asks whether a
  check has ever failed. Use for "prove the check bites", "re-prove the
  boundary checks", "the check has never failed", "coverage.json", "put
  prove --verify in CI", "พิสูจน์ว่า check จับได้จริง", "re-prove หลังอัปเกรด",
  "เช็กว่า gate ยังทำงาน". Not for deciding or changing a convention
  (conventions), for showing that a feature works at runtime (verify), or
  for reviewing a diff (review). The script lives at `scripts/prove.py` next
  to this file.
---

# Prove

A check nobody has seen fail may be checking nothing. Proving a rule means
planting the mistake it exists for in a scratch copy, running the project's
own check, and seeing the rule id and the offending file come back. Then the
result is sealed so that dropping, weakening or quietly editing the rule
shows up in review.

`prove` does one job: make the check honest. It does not decide what the
rules should be, and it does not show that a feature runs.

## 1. Read what is being proven

Read `.conventions/rules.json` (`check`, `timeout`, `rules`, `templates`,
`units`) and `.conventions/coverage.json` when it exists. Read the ADRs the
rules name when a failure is not obvious. Do not edit rules, probes or
`AGENTS.md` here: a wrong rule goes back to conventions.

No `.conventions/` → say so and stop. There is nothing to prove.

## 2. Run it

```bash
python3 <skill-dir>/scripts/prove.py --root .
```

`<skill-dir>` is the folder holding this SKILL.md (`${CLAUDE_SKILL_DIR}` in
Claude Code). To prove one rule while iterating:

```bash
python3 <skill-dir>/scripts/prove.py --root . --rule <rule-id>
```

The script copies the project to scratch and, for every enforced rule:

- the clean tree passes;
- each `violation` file makes the check fail, naming the rule id and the
  file;
- each `legal` file passes, which shows the check runs at all;
- every template is copied to its `sample` path, renamed, and checked.

It writes `.conventions/coverage.json`: each rule's text, check, enforcer
config, probes, exceptions, evidence, `covers`, `units`, and the dates that
defer, retire or replace it.

Before proving, follow the project's "Run locally" line once when it has one:
start it, sign in the local way, call one route of the template's sample.
Every check can pass on a project nobody can start. When it cannot be started
here, say so in the report and leave that gap as an `open` item. Showing that
a feature works at runtime is the `verify` skill's job, not this one.

## 3. Read failures correctly

- **A violation passed the check** → the check is wrong, not the probe. Fix
  the check, then run again. Never weaken a probe to make it pass.
- **A legal file was refused** → the check rejects something the decision
  allows. Fix the check.
- **The clean tree fails** → the project is already violating a rule. That
  is a finding for refactor or the owner, not something to hide by editing
  the rule.
- **A rule has no exam** → it needs `notApplicable`, `deferred`,
  `proseOnly`, `candidate` or `retired` with a reason, or an `open`
  question. Hand that to conventions; do not invent probes here.
- **A rule fails for a broken record** (missing ADR, expired exception, a
  unit no rule touches, a path that matches nothing) → hand it to
  conventions with the exact message.

Only one rule is fixed at a time: a run with several new failures has several
causes, and fixing them together turns into guessing.

## 4. Seal and verify

A normal run seals `coverage.json`. In CI, run:

```bash
python3 <script> --verify --root .
```

`--verify` fails when a rule, its text, check, enforcer config, probes,
exceptions, evidence, `covers`, `units`, or a defer/retire date changed since
the seal. It also fails on expired exceptions, a `revisit` date past, a rule
that stops being caught, an accepted ADR with no `Decided-by:`, and hidden
characters in the files agents read as instructions.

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
a run proves the new tree.

## 6. Report

For each rule: id, what it caught (probe file and the error line), or the
reason it was not proven. Then the seal result, the rules still waiting for a
decision, and anything that needs the owner (a CI change, a copied script,
an expired exception). Do not report "all good" without the rule-by-rule
lines.
