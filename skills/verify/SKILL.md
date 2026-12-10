---
name: verify
description: >-
  Show that a finished feature actually works, not only that its checks pass:
  launch the app, check it is healthy, drive the behaviour the spec promised,
  save the evidence (logs, exit codes, screenshots), then clean up. Keeps a
  feature map of how to launch and drive each feature next time. Use when
  someone asks "does it really work", "test this feature", "prove the feature
  works", "ลองรันจริง", "พิสูจน์ว่าฟีเจอร์นี้ทำงาน", "ทดสอบก่อนส่ง", or after
  a unit is built and before review. Not for proving a check catches
  violations (prove), for writing unit tests (add-unit/change-unit), or for
  a whole-repo audit (audit).
---

# Verify

A green check says the code obeys the rules. It does not say the screen
loads, the endpoint answers, or the migration ran. Verify drives the feature
the way a user would and leaves artifacts someone else can open.

This skill runs things. It does not change product code; a bug it finds is a
finding for `change-unit`, not a fix here.

## 1. Know what to prove

Read the spec (`docs/specs/`), its user-visible behaviour and acceptance
criteria, the rule ids it keeps, and the feature map
(`docs/verify/feature-map.md`) when it exists. The acceptance criteria are
the script; do not invent extra scenarios to look thorough.

No spec → use the request's own words as the criteria and say the spec is
missing. No `.conventions/` → say so; the feature can still be driven, but
the rules it should keep are unknown.

## 2. Launch

Find how the project runs, in this order: the README's "Run locally", the
package manifest scripts, a compose file, the CI file, `AGENTS.md`. Record
the exact command and the port or URL. Use a scratch copy or an isolated
port and data directory when the project allows it; never point tests at
production or at data the owner did not offer.

Keep every process you start in a list with its PID and working directory,
so cleanup is exact.

## 3. Doctor

Before driving the feature, check that the environment can answer:

- the process is up and the port responds;
- dependencies and migrations are in the state the app expects;
- required env vars are present (names only, never values);
- the local sign-in works, if the app needs one.

If any of these fails, stop and report **fail** with what is missing and
the command output. An app that cannot start is not "verified". Never skip
the scenario and call it a pass.

## 4. Drive

Act through the highest seam the spec names: the route handler, the use case,
or the UI. Do what the acceptance criterion describes, in order, with real
input. For each criterion, record:

- the action;
- the observed result (status, body, screen text, row count);
- whether it matches the criterion.

A behaviour that needs a signed-in user: use the local sign-in path, not a
production account. A behaviour that deletes data: use the scratch copy.
Anything that would send, pay or post outside the machine is out of scope;
say it was not driven.

## 5. Evidence

Write to `docs/verify/<YYYY-MM-DD>-<slug>/`:

- `run.log` — the launch command, the drive steps, exit codes, and errors,
  with secrets and personal data removed;
- `evidence.md` — one line per acceptance criterion: `AC 1: pass — <what you
  saw> (screenshot.png)`;
- screenshots, HTML snapshots or response bodies when the result is visual
  or wide. An assertion in a log is not an artifact a reviewer can open.

Do not write a summary that says "works" without the per-AC lines. A
criterion that was not driven is `not run` with the reason, never `pass`.

## 6. Clean up

Stop every process you started, remove scratch data and volumes, restore
files you changed for the test, and confirm the port is free. Say what was
cleaned and what was left, and why. A verification that leaves a server
running is a bug in the verification.

## 7. Update the feature map

In `docs/verify/feature-map.md`, one row per feature: what it is, how to
launch it, the seam to drive, one known-good evidence folder, and anything
that must exist first (seed data, a local account). This is what makes the
next verification minutes instead of an investigation. Keep it current when
a feature's entry point moves.

## 8. Report

```text
Feature: <name>   Spec: <path | none>
Launch: <command> (pid …, port …) — up | failed
AC 1: pass | fail | not run — <what you saw>
…
Evidence: docs/verify/<date>-<slug>/
Cleanup: <stopped, removed>
Could not verify: <service, permission, environment>
```

Report the failure and the missing prerequisite first. Never soften a failed
launch into "partially verified".

## A project's own verification skill

When a project verifies the same stack often, copy
`references/verification-skill-template.md` into the project's skill folder
(for example `.claude/skills/verify-<project>/SKILL.md`) and fill in the
launch, doctor, drive and cleanup commands. The project-local skill holds
the specifics; this skill holds the method. Create it only when the owner
asks; do not install skills outside the project without a yes.
