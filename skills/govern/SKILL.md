---
name: govern
description: >-
  Agree how a software project is built, with its owner, once: what a unit is
  and where it lives, which units may use which, the contracts every unit
  shares (errors, money, time, ids, auth), templates for new units, and the
  checks that hold it in CI, each proven to fail on a real violation. Works
  for any language, framework or project type (API, web, mobile, worker, CLI,
  monorepo); reads the stack from the project. Use when starting or adopting
  a repo with no `.conventions/`, when someone wants to change a convention,
  or add lint or architecture rules that stop one module importing another's
  internals — "decide the
  architecture", "lock the structure", "lint against imports across
  features", "change the error format", "set up conventions for this repo", "agents keep
  putting files in the wrong place", "re-prove the checks after the
  upgrade", "prove the check really catches it". Every check is proven to fail on a
  planted violation and sealed. Formerly conventions and prove. Not for what
  a feature must do (grill), formatter or style settings with no unit rule,
  building or changing a unit (build-unit), or fixing code that breaks a
  convention (refactor).
---

# Govern

Every unit written later copies whatever it reads first, so an unrecorded or
contradictory convention gets copied a dozen times before anyone notices.
This skill governs how code is built, not what a feature does (that is
`grill`). It makes each convention a decision the owner takes once, records it
where people and agents read it, and installs a check that fails in CI — then
proves the check fails on a real violation.

This file is the session guide. The mechanics live in `references/` and are
read only when that step is running: `../grill/references/grilling.md`
(how to ask, shared with `grill`), `checks.md`
(building a check), `record.md` (ADRs, `AGENTS.md`, ownership),
`deciding.md` (one open point), `escalation.md` (when to stop),
`sources.md` (where knowledge of the stack comes from), `prove.md`
(planting violations and sealing), and `rules-format.md` (the JSON).

## Start here

| Situation | Do |
|---|---|
| No `.conventions/rules.json` | **Setup** below. |
| Record exists, rule changes | **Revise** below. |
| One point is undecided (from build-unit, audit) | **Point** below. |
| `interview.md` exists from a stopped session | **Resume** below. |
| The checks need re-proving (an upgrade, a rename) | **Re-prove** below. |

Do not interview a project that already has a record, and do not re-ask what
`interview.md` answers.

## Setup

Two sizes; recommend one, ask once, and write the choice in
`interview.md`:

- **quick** — the default when the project already has code. Read the code
  (step 1), confirm the structure in one message (step 2, without the file
  pairs), then record (step 4): one ADR for the structure, `rules.json` with
  the check command the project already runs and every structural rule as
  `candidate`, and `AGENTS.md` with the guidance and
  the Flows. No interview beyond step 2, no new check, no prove. It takes
  minutes; the report says plainly that no rule is checked yet, and that
  the `correct` skill builds a check the first time a rule is broken (or
  run small later to build them now).
- **small** — the default for a project with no code yet, or when the owner
  wants checks now. Decides only what the first unit cannot be built
  without, builds and proves those checks, and skips the CODEOWNERS and
  hook offers (listed as next steps).

Quick runs steps 1, 2, 4 and 7; small runs all of them. Everything else is
decided when a unit first needs it ("Point" below): a rule made before any
code touches it is a guess. An owner who asks for every topic now gets small,
then one Point per topic the code already touches, at most ten questions a
round; a topic nothing touches yet is one line in `interview.md` under
"Later", with what makes it due.

**1. Read before asking.** The request; `AGENTS.md`/`CLAUDE.md`;
`GLOSSARY.md` or `CONTEXT.md`; `docs/adr/`; README, lint/build config, CI,
dependency manifest; enough code to see how units are built; the last 30
commit subjects, hooks and PR checks. Note where the code does one thing two
ways — an agent copies whichever side it reads first.

No code yet: ask workload, which parts exist and whether they share a repo,
each part's stack, how code splits into units, and what is inside a unit — in
that order, each answer shaping the next.

Then find the sources for each part's stack (with no code yet, right after
the stack is answered, before asking how code splits): installed skills
first, else the official docs a subagent reads; a skill is installed only on
the owner's yes. Name the maintained tool for each check too; the ones the
project lacks go on an install list in step 2. Write them to `interview.md`. `references/sources.md` is
the method. Recommendations from here on rest on those sources, not on
memory.

**2. Confirm the structure in one message** the owner can answer "yes" to or
correct line by line:

- what a unit is, where units live, and where shared code, wiring,
  migrations and tests live;
- which unit may use which, and through what (a public file, a port,
  nothing); for layers, one line per edge;
- the check command the project already has, or that it has none, and
  the tools to add for the checks (small);
- each place as a folder (`src/db/`, not `src/db/schema.ts`);
- one file that must be refused and one that must pass per boundary,
  including `known-places` and `unit-shape` unless the owner turns them
  `off` and says why;
- the names shared code exports, so a legal probe compiles.

The owner fixes the probe pair now, before any check exists: the agent that
writes a check does not also write its exam. Owner unreachable → a fresh
subagent writes them from the structure statement, including one disguised
violation per boundary; wait for it (never in the background: the record
is not written without its files, and a session can end while it runs). No
subagent → write them yourself and say so in `QUESTIONS.md`.

**3. Ask only what the code does not answer.** Build the design tree and ask
the frontier whose parents are decided; stop when an answer would no longer
change a rule, a template or the next unit. `../grill/references/grilling.md` is the
method. Check the applicable packs (`references/packs/`: `api`, `web`,
`mobile`, `worker`, `library`, plus `common`) so nothing usual is forgotten;
a pack is questions, never answers.

Two things are never skipped: every decision a check holds, or should hold,
gets a `rules.json` entry, and every business rule the README implies goes to
`QUESTIONS.md` for the `grill` skill. Read the README for the
shape of the domain too: something one party can claim at a time (a slot, a
seat, stock), something that moves through stages (booked, shipped), and any
"within N hours" rule each open a question. In small mode, cover only the
"First unit runs" item and what the README or an ADR already decides; on a
running project that item only records how it runs today — what is missing is
a `candidate` with `proposed`, not built now. An ambiguous term is a domain question for `grill`,
which owns `GLOSSARY.md`; this skill never writes it.

**4. Record.** An ADR, its `rules.json` entry, and the `AGENTS.md` guidance
and Flows, in the formats of `references/record.md`. A decision a check can
hold gets exactly one entry. One that no tool can see stays in its ADR, on a
`Not checked:` line that says who holds it; listing it as a rule would make it
look enforced. A rule is `enforced`
only once the owner accepts its ADR; until then it is `candidate`. Write
answers to `interview.md` as they arrive; create it even when nothing was
answered, listing what the request and README settled and pointing to
`QUESTIONS.md`.

**5. Build the checks.** Try the higher rungs first: architecture, then
types, then lint/CI, then a test, and only then a rule with a probe. Build
one rule at a time and run `prove.py --rule <id>` before the next.
`references/checks.md` holds the enforcer ladder, hooks, `covers`, probes and
templates. Hooks and `CODEOWNERS` need the owner's yes.

**6. Prove.** Run `scripts/prove.py` (next to this file) as
`references/prove.md` says: it plants each violation in a scratch copy and
seals `coverage.json`. Copy it to `.conventions/prove.py` and put
`--verify` in CI. Before handing off, follow the "Run
locally" line once. A probe that is not caught means the check is wrong:
fix the check, never weaken the probe.

**7. Report.** What was decided and by whom (code, request, owner,
proposed), what enforces each rule and the prove result, contradictions
found, what is still open, and anything that needs the owner's yes (a CI
change, a hook). Name what this skill does not decide and who should:
business rules and terms (`grill`), design, deploy, infra,
monitoring, cost, and what agents may do on a machine.

## Revise

1. A new ADR supersedes the old; update `rules.json` (and probes), the
   enforcer, templates and guidance; re-prove.
2. List the existing units that now break the rule and ask: fix now (the
   `refactor` skill, one spec per rule) or record exceptions.
3. Never change a rule's probes and its check in the same step without the
   owner seeing the new probes first. Unreachable owner → a fresh subagent
   writes the probes, as in step 2. This skill does not rewrite units.

## Re-prove

After a tool or linter upgrade, a unit rename, a template change, a removed
exception or a change to `units.at`, run the whole set again and seal it;
`references/prove.md` has the commands and how to read a failure. A
violation that passes means the check is wrong: fix the check, never the
probe. Report rule by rule, never "all good".

## Point (one open decision)

build-unit or audit hit a decision the record does not make.
`references/deciding.md` holds the five steps; `references/escalation.md`
says when to stop and ask: money, deleting data, permissions, a schema, or a
public contract. Decide one point, not the pack around it.

## Resume

Read `.conventions/interview.md`, continue from the unanswered questions, and
do not re-ask what it records as answered. A session that cannot write the
record puts the same text in a `decision` issue instead of forcing the edit.

## Rules of thumb

- One checkable decision, one `rules.json` entry: `enforced`, `candidate` or
  `off`. The rest is a `Not checked:` line in the ADR.
- Enforced needs the owner's accepted ADR; an agent's own recommendation is
  `candidate`.
- `off` is for a structure rule the project does not want, or a check the
  owner chose to wait for (with a `revisit` date).
- Ask only what changes a rule, a template or the next unit; find facts
  yourself.
- Only the owner accepts a decision; until then it is `proposed`.
- The probe is fixed before the check; never weaken it to get green.
- A README that rules something out is a decision; what it leaves unclear is
  a question. Never create a directory the project does not have.
- Quick is the default on existing code, small on a new project.
  What no unit needs yet is a "Later" line, not a rule.
- Talk to the owner in their words: "a file the check must refuse", not
  probe; "not checked yet", not `candidate`.
- This skill never writes `GLOSSARY.md` and never rewrites units.

## Done when

- [ ] `rules.json` validates, and every ADR decision has an entry or a
      `Not checked:` line.
- [ ] Every enforced rule has an ADR the owner accepted, saying what called
      for it (a mistake or a choice made up front); the rest has a state
      and, where needed, a `revisit` date.
- [ ] Small: every enforced rule is proven (violation caught,
      legal file passes) and the template has `from`, `sample` and its
      `<dir>.md`. Quick: no rule is enforced, and the report says so.
- [ ] `AGENTS.md` has the guidance, the Flows and a "Run locally" line.
- [ ] The report lists what is open and what still needs the owner's yes.
