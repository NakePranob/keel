# Govern Setup

The steps behind `govern`'s **Setup** entry point.

Two sizes; recommend one and ask once:

- **quick**: the default when the project already has code. Read the code
  (step 1), confirm the structure in one message (step 2, without the
  examples), then record (step 4): `AGENTS.md` with Structure, Rules, the
  guidance and the Flows, and an ADR only for a structure decision that passes
  `adr.md`. A rule the project's check already holds needs no row once you have
  seen that check fail on one planted violation (`checks.md`, "See it fail");
  until then it is a row, `not yet: <tool> should hold it, not seen failing`.
  The others say `not yet` or `review`. No interview beyond step 2, no new
  check. It takes minutes; the report says plainly which rules nothing checks
  yet, and that the `correct` skill builds a check the first time one is
  broken (or run small later).
- **small**: the default for a project with no code yet, or when the owner
  wants checks now. Decides only what the first unit cannot be built without,
  builds those checks and sees each one fail. The CODEOWNERS and hook offers
  are listed as next steps.

Quick runs steps 1, 2, 4 and 6; small runs all of them. Everything else is
decided when a unit first needs it ("Point" in `SKILL.md`). An owner who asks
for every topic now gets small, then every topic the code already touches as
one interview (step 3); a topic nothing touches yet is one line under `Later`
in `QUESTIONS.md`.

**Chaotic repo?** No consistent unit, tangled BE/FE folders, zero tests, or
checks already red → read `references/brownfield.md` before step 2.

## 1. Read before asking

The request; `AGENTS.md`/`CLAUDE.md`; `GLOSSARY.md` or `CONTEXT.md` (both
present: merge into one, repoint every link); `docs/adr/`; README, lint/build
config, CI, dependency manifest; enough code to see how units are built; the
last 30 commit subjects, hooks and PR checks. Note where the code does one
thing two ways: an agent copies whichever side it reads first.

No code yet: ask workload, which parts exist and whether they share a repo,
each part's stack, how code splits into units, and what is inside a unit, in
that order, each answer shaping the next.

Then find the sources for each part's stack (with no code yet, right after the
stack is answered, before asking how code splits): installed skills first,
then skills found with `npx skills find`, else the official docs a subagent
reads; each skill is installed only on the owner's yes to that one, and only
in the project: list them apart from the structure message, since a yes to the
structure or to "your recommendations" is not a yes to a skill. Name the
maintained tool for each check too; the ones the project lacks go on an
install list in step 2. `references/sources.md` is the method. Recommendations
from here on rest on those sources, not on memory.

## 2. Confirm the structure in one message

The owner can answer "yes" or correct line by line:

- what a unit is, where units live, which one to copy, and where shared
  code, wiring, migrations and tests live, each as a folder (`src/db/`, not
  `src/db/schema.ts`);
- which unit may use which, and through what (a public file, a port,
  nothing); for layers, one line per edge;
- the check command the project already has, or that it has none, and
  the tools to add for the checks (small);
- small: one file that must be refused and one that must pass per boundary,
  including `known-places` and `unit-shape` unless the owner turns them down
  (`structure-checks.md`, "Structure rules").

The owner settles the examples now, before any check exists: the agent that
writes a check does not also write its exam. Owner unreachable → a fresh
subagent writes them from the structure statement, with one disguised
violation per boundary; wait for it. No subagent → write them yourself and
say so in the report.

## 3. Ask what the code does not answer

`../grill/references/grilling.md` is the method: one subject each round, until
nothing is open. Grow the tree from this project first, then check it against
the applicable packs (`references/packs/`: `api`, `web`, `mobile`, `worker`,
`library`, plus `common`) for anything usual you missed; a pack is questions,
never answers. Say what the code does today beside each question, and name the
source a recommendation rests on, or that it rests on none. Small puts on the
tree only what the first unit cannot be built without.

Read the README for the shape of the domain too: something one party can claim
at a time, something that moves through stages, and any "within N hours" rule
each open a question. Every business rule it implies goes to `QUESTIONS.md`
for `grill`, which also owns the glossary.

## 4. Record

`references/record.md` and `references/record-templates.md` have the formats;
`references/adr.md` has the ADR. Write each answer as it arrives, once. Only
the owner accepts an ADR; until then it is `proposed`, with its question in
`QUESTIONS.md`.

## 5. Build the checks

One rule at a time, as `references/checks.md` says: pick the highest level
that holds it, wire it into the one check command, then see it fail on each
example and pass on the good one. Then the rule's row goes. Follow the "Run
locally" line once. Hooks (`references/hooks.md`) and `CODEOWNERS` need the
owner's yes; CI and branch protection for other agents are in `references/ci.md`.

## 6. Report

What was decided and by whom (code, request, owner, proposed); per rule, what
holds it and the red line it was seen to print, or that nothing does yet;
contradictions found; what is still open; and anything that needs the owner's
yes (a CI change, a hook). Never "all good" without the rule-by-rule lines.
Name what this skill does not decide and who should: business rules and terms
(`grill`), visual aesthetics, deploy, infra, monitoring, cost, and what agents
may do on a machine.
