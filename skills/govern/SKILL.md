---
name: govern
description: >-
  Agree with the owner how a project is built, and hold it with checks seen
  failing: what a unit is and where it lives, what may import what, the
  contracts units share, the unit others copy. Use when a repo has no
  recorded conventions, when agents put files in the wrong place, to decide
  or change a convention or the architecture, to add a lint or boundary rule
  between modules, or to prove a check really catches its violation. What a
  feature must do is grill.
---

# Govern

Every unit written later copies whatever it reads first, so an unrecorded or
contradictory convention gets copied a dozen times before anyone notices.
This skill governs how code is built, not what a feature does (that is
`grill`). It makes each convention a decision the owner takes once, writes it
where people and agents read it, and lets the project's own linter, types and
tests hold it in CI, after seeing them fail on a real violation.

keel adds no config, script or folder of its own to the project: the record is
`AGENTS.md`, `docs/adr/` and `QUESTIONS.md`.

The details live in `references/` and are read only when that step is
running: `../grill/references/grilling.md` (how to ask, shared with `grill`),
`record.md` (what to write and where), `adr.md` (when a decision gets an ADR,
and what happens when it changes), `checks.md` (building a check and
seeing it fail), `deciding.md` (one open point), `escalation.md` (when to
stop), `sources.md` (where knowledge of the stack comes from).

## Start here

| Situation | Do |
|---|---|
| `AGENTS.md` has no `## Rules` | **Setup** below. If `QUESTIONS.md` shows a setup that stopped, continue from its open questions. |
| The record exists, a rule changes | **Revise** below. |
| One point is undecided (from build-unit, audit) | **Point** below. |
| A check's tool was upgraded, or a check is doubted | **See it fail again** below. |

A project with a record is revised, not interviewed again.

## Setup

Two sizes; recommend one and ask once:

- **quick**: the default when the project already has code. Read the code
  (step 1), confirm the structure in one message (step 2, without the
  examples), then record (step 4): `AGENTS.md` with Structure, Rules, the guidance and
  the Flows, and an ADR only for a structure decision that passes `adr.md`. A rule the project's
  check already holds needs no row once you have seen that check fail on one
  planted violation (`checks.md`, "See it fail"); until then it is a row, `not
  yet: <tool> should hold it, not seen failing`. The others say `not yet` or
  `review`. No interview beyond step 2, no new check. It takes minutes; the
  report says plainly which rules nothing checks yet, and that the `correct`
  skill builds a check the first time one is broken (or run small later).
- **small**: the default for a project with no code yet, or when the owner
  wants checks now. Decides only what the first unit cannot be built without,
  builds those checks and sees each one fail. The CODEOWNERS and hook offers
  are listed as next steps.

Quick runs steps 1, 2, 4 and 6; small runs all of them. Everything else is
decided when a unit first needs it ("Point" below): a rule made before any
code touches it is a guess. An owner who asks for every topic now gets small,
then every topic the code already touches as one interview (step 3); a topic
nothing touches yet is one line under `Later` in `QUESTIONS.md`.

**1. Read before asking.** The request; `AGENTS.md`/`CLAUDE.md`;
`GLOSSARY.md` or `CONTEXT.md` (both present: merge into one, repoint every
link); `docs/adr/`; README, lint/build config, CI,
dependency manifest; enough code to see how units are built; the last 30
commit subjects, hooks and PR checks. Note where the code does one thing two
ways: an agent copies whichever side it reads first.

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

**2. Confirm the structure in one message** the owner can answer "yes" to or
correct line by line:

- what a unit is, where units live, which one to copy, and where shared
  code, wiring, migrations and tests live, each as a folder (`src/db/`, not
  `src/db/schema.ts`);
- which unit may use which, and through what (a public file, a port,
  nothing); for layers, one line per edge;
- the check command the project already has, or that it has none, and
  the tools to add for the checks (small);
- small: one file that must be refused and one that must pass per boundary,
  including `known-places` and `unit-shape` unless the owner turns them down
  (`checks.md`, "Structure rules").

The owner settles the examples now, before any check exists: the agent that
writes a check does not also write its exam. Owner unreachable → a fresh
subagent writes them from the structure statement, with one disguised
violation per boundary; wait for it. No subagent → write them yourself and
say so in the report.

**3. Ask what the code does not answer.** `../grill/references/grilling.md` is
the method: the whole frontier each round, until it is empty. What belongs on
the tree is every decision that would change a rule, the unit others copy or
the next unit. Grow it from this project first, then check it against the
applicable packs (`references/packs/`: `api`, `web`, `mobile`, `worker`,
`library`, plus `common`) for anything usual you missed; a pack is questions,
never answers. Say what the code does today beside each question, and name the
source a recommendation rests on, or that it rests on none. Small puts on the
tree only what the first unit cannot be built without: what a unit is, where
it lives, who may use whom, the structure rules, the check command, the unit to
copy and how the first unit runs.

Read the README for the shape of the domain too: something one party can
claim at a time (a slot, a seat, stock), something that moves through stages
(booked, shipped), and any "within N hours" rule each open a question. Every
business rule it implies goes to `QUESTIONS.md` for the `grill` skill, which
also owns the glossary; `grill` writes it. In small mode, cover only
the "First unit runs" item and what the README or an ADR already decides; on a
running project that item only records how it runs today.

**4. Record.** `references/record.md` has the formats of Structure, Rules,
guidance and Flows in `AGENTS.md`; `references/adr.md` has the ADR. Write each
answer as it arrives, once, in the place "Where a decision goes" gives it: most
need no ADR, and a long explanation never goes in `AGENTS.md`. Only the owner accepts an ADR;
until then it is `proposed`, with its question in `QUESTIONS.md`. An owner who
says "record your recommendations as proposed" gets exactly that: `proposed`
ADRs, and rows marked `proposed`.

**5. Build the checks.** One rule at a time, as `references/checks.md` says:
pick the highest level that holds it, wire it into the one check command, then
see it fail on each example and pass on the good one. Then the rule's row goes:
the check's own message carries it. Follow the "Run locally" line once: every
check can pass on a project nobody can start. Hooks and `CODEOWNERS` need the
owner's yes.

**6. Report.** What was decided and by whom (code, request, owner,
proposed); per rule, what holds it and the red line it was seen to print, or
that nothing does yet; contradictions found; what is still open; and anything
that needs the owner's yes (a CI change, a hook). Never "all good" without the
rule-by-rule lines. Name what this skill does not decide and who should:
business rules and terms (`grill`), design, deploy, infra, monitoring, cost,
and what agents may do on a machine.

## Revise

1. Settle the examples with the owner, then change the check or the row, and
   the model unit; see the check fail. If the old decision has an ADR, write a
   new whole one and delete it (`references/adr.md`, "When the decision
   changes"). Then search for the old rule's words: every other place that
   still states it is fixed or turned into a link.
2. List the existing units that now break the rule and ask: fix now (the
   `refactor` skill, one spec per rule) or grant exceptions. This skill does
   not rewrite units.

## See it fail again

After an upgrade or a move that can silence a check, or when someone doubts
one, run `checks.md` "See it fail" for the rules that tool holds. A violation
that passes means the check is wrong: fix the check, never the example. Report
rule by rule.

## Point (one open decision)

build-unit or audit hit a decision the record does not make.
`references/deciding.md` holds the steps; `references/escalation.md`
has the test for when to stop and ask. Decide one point, not the pack around it.

## Rules of thumb

- A rule leaves the Rules table only when a check holding it was seen failing.
- A line in `AGENTS.md` is there because an agent would get it wrong and
  nothing would say so.
- A maintained linter before a home-made test.
- A README that rules something out is a decision; what it leaves unclear is
  a question. Never create a directory the project does not have.
- Quick is the default on existing code, small on a new project.
- Talk to the owner in their words: "a file the check must refuse".

## Done when

- [ ] `AGENTS.md` has Structure, Rules, the guidance and the Flows, and a
      person can read the Rules in a minute; the file is under about 150
      lines.
- [ ] Every row says why and is `review` or `not yet` with the reason; every
      rule without a row has a check that was seen failing.
- [ ] Every ADR written here passes the three questions in `adr.md`, holds one
      decision, and nothing in `docs/adr/` has stopped being true.
- [ ] No planted file is left (`git status`), and the check is green.
- [ ] The report lists what is open and what still needs the owner's yes.
