# Run the feature

The mechanics behind `review` step 6: a green check says the code obeys the
rules, not that the screen loads or the endpoint answers. Drive the feature
the way a user would and leave evidence someone else can open. This changes
no product code; a bug found here is a `must` finding for `build-unit`.

Run it only when `review` step 6's `Review run:` gate allows it and there is
something to launch that the tests do not already exercise: a server, a
screen, a CLI, a job, a migration. If `AGENTS.md` sets `Review run: off`, skip
immediately. If it is `changed-ui` (the default) and neither
`docs/verify/feature-map.md` nor a `verify-<project>` skill exists, stop and
report `not run (no verify recipe)` rather than spending tokens rediscovering
startup steps. When the feature is reachable only through the same function
calls the tests make, the passing tests are the evidence: say so and stop
here. Drive only the rules and surfaces touched by the diff.

Start from the spec's numbered rules and their examples, plus the
feature map (`docs/verify/feature-map.md`) when it exists; no spec → the
request's own words, and say so. Every rule gets driven. Then use the feature
as someone who has not read the rules, and as someone trying to get more than
they allow: the examples are what the owner already thought of.

## 1. Launch

Find how the project runs, in this order: the README's "Run locally", the
package manifest scripts, a compose file, the CI file, `AGENTS.md`. Record
the exact command and the port or URL. Use a scratch copy or an isolated
port and data directory when the project allows it; never point tests at
production or at data the owner did not offer.

Keep every process you start in a list with its PID and working directory,
so cleanup is exact.

## 2. Doctor

Before driving the feature, check that the environment can answer:

- the process is up and the port responds;
- dependencies and migrations are in the state the app expects;
- required env vars are present (names only, never values);
- the local sign-in works, if the app needs one.

If any of these fails because **this diff broke startup**, stop and report
**fail** (`must`) with the command output. If it fails because the
**environment lacks prerequisites** (Docker, cloud OAuth, secrets, simulator),
stop and report **not run (unproven)** with what is missing so the owner can
run it or supply env — never call it a pass and never loop on it.

## 3. Drive

Act through the highest seam the spec names: the route handler, the use case,
or the UI. Do what the acceptance criterion describes, in order, with real
input. For each criterion, record:

- the action;
- the observed result (status, body, screen text, row count);
- whether it matches the criterion.

What you tried beyond the rules is recorded the same way, as `Tried:`. One that
goes wrong is a finding in the Bugs list.

A behaviour that needs a signed-in user: use the local sign-in path, not a
production account. A behaviour that deletes data: use the scratch copy.
Anything that would send, pay or post outside the machine is out of scope;
say it was not driven.

## 4. Evidence

Put the evidence in the review report, one line per rule: `Rule 1: pass —
<what you saw>`. Save files to `docs/verify/<YYYY-MM-DD>-<slug>/` (gitignored run evidence,
never committed) only for what a line cannot hold: a screenshot, an HTML
snapshot, a wide response body. Never commit a run log; it is stale after the
next commit.

Do not write a summary that says "works" without the per-rule lines. A
criterion that was not driven is `not run` with the reason, never `pass`.

## 5. Clean up

Stop every process you started, remove scratch data and volumes, restore
files you changed for the test, and confirm the port is free. Say what was
cleaned and what was left, and why. A verification that leaves a server
running is a bug in the verification.

## 6. Update the feature map

Only when the app has a launch command a later run would have to rediscover
(under `parallel`, report the row instead of editing this file):
in `docs/verify/feature-map.md` (committed), one row per feature: what it is,
how to launch it, the seam to drive, and anything that must exist first (seed
data, a local account). Keep it current when a feature's entry point moves.

## 7. Report

```text
Feature: <name>   Spec: <path | none>
Launch: <command> (pid …, port …) — up | failed
Rule 1: pass | fail | not run — <what you saw>
…
Tried: <what> — <what you saw>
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
asks; never install a skill outside the project.

Before handing it over, follow it yourself once from a clean start: launch,
doctor, drive one feature, save the evidence, clean up, and see that the evidence
is still there. Fix what fails and run it again. One that nobody has run is a
draft: say so, and name the step that could not run.
