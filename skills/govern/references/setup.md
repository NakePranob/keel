# Govern Setup

The steps behind `govern`'s **Setup** entry point.

The first time, setup covers the whole project; after that, one part: the app,
package or stack that Structure does not describe yet. What is recorded for the
rest of the repo settles only what is true everywhere.

Two sizes; recommend one and ask once. The default follows the part, not the
repo:

- **quick**: the default when the part already has code. Read the code
  (step 1), confirm the structure in one message (step 2, without the
  examples), then record (step 4): `AGENTS.md` with Structure, Rules, the
  Guidance and Flows, and an ADR only for a structure decision that passes
  `adr.md`. A rule the project's check already holds needs no row once you have
  seen that check fail on one planted violation (`checks.md`, "See it fail");
  until then it is a row, `not yet: <tool> should hold it, not seen failing`.
  The others say `not yet` or `review`. No interview beyond step 2, no new
  check; the scan in step 3 still runs, and what it leaves open goes to
  `QUESTIONS.md`. The report says which rules nothing
  checks yet, what the scan left open, and that the `correct` skill builds a
  check the first time a rule is broken (or run small later).
- **small**: the default for a part with no code yet, or for checks now. Decides what the known work needs, not only the first unit,
  builds the checks and sees each one fail.
  The CODEOWNERS, hook and blocked-action offers are listed as next steps.

Quick runs steps 1, 2, the scan of 3, 4 and 6; small runs all of them.
What nothing known needs waits in `QUESTIONS.md`, and is decided when something
does ("Point" in `SKILL.md`). An owner who asks for every topic now
gets small, then every topic the code already touches as one interview (step 3).

**Chaotic repo?** No consistent unit, tangled BE/FE folders, zero tests, or
checks already red → read `references/brownfield.md` before step 2.

## 1. Read before asking

The request; `AGENTS.md`/`CLAUDE.md`; `GLOSSARY.md` or `CONTEXT.md` (both
present: merge into one, repoint every link); `docs/adr/`; README, lint/build
config, CI, dependency manifest; enough code to see how units are built; the
last 30 commit subjects, hooks and PR checks. Note where the code does one
thing two ways: an agent copies whichever side it reads first.

No code yet: ask workload, which parts exist and whether they share a repo,
each part's stack (`references/choosing-tools.md`: from the whole work, not its
first unit), how code splits into units, and what is inside a unit, in that
order, each answer shaping the next.

Then find the sources for each part's stack (with no code yet, right after the
stack is answered, before asking how code splits): installed skills first,
then skills found with `npx skills find`, else the official docs a subagent
reads; each skill is installed only on the owner's yes to that one, and only
in the project: list them apart from the structure message, since a yes to the
structure or to "your recommendations" is not a yes to a skill.
`references/sources.md` is the method. Recommendations from here on rest on
those sources, not on memory.

## 2. Confirm the structure in one message

The owner answers "yes" or corrects line by line:

- what a unit is, where units live, which one to copy, and where shared
  code, wiring, migrations and tests live, each as a folder (`src/db/`, not
  `src/db/schema.ts`);
- which unit may use which, and through what (a public file, a port,
  nothing); for layers, one line per edge;
- what it is built with: the table of `references/choosing-tools.md`, with the
  tools for the checks on it (small);
- the check command the project already has, or that it has none;
- small: one file that must be refused and one that must pass per boundary,
  including `known-places` and `unit-shape` unless the owner turns them down
  (`structure-checks.md`, "Structure rules").

The owner settles the examples now, before any check exists: the agent that
writes a check does not also write its exam. Owner unreachable → a fresh
subagent writes them from the structure statement, with one disguised
violation per boundary; wait for it. No subagent → write them yourself,
mark each rule `unproven (self-tested)` in `QUESTIONS.md`, and say so in the
report.

## 3. Ask what the code does not answer

**Scan.** Grow the topics from this project first, then open the packs that
apply to this part (`references/packs/`: `api`, `web`, `mobile`, `worker`,
`library`, plus `common`) for anything usual you missed; a pack is questions,
never answers. Each topic ends in one place:

- the code settles it, and did before the question was open → nothing to write;
- the known work needs it, first unit or last → ask it now (small), or make it an
  open question in `QUESTIONS.md` and show it in the report, with your
  recommendation (quick);
- nothing known needs it → `Later` in `QUESTIONS.md`.

Then name the packs on the `Covered` line (`references/record.md`,
"`QUESTIONS.md`"). A topic the owner puts off is not answered: it is an open
question that says which work waits for it, and that work begins by asking it.
It puts off only itself (`choosing-tools.md`, "Now or later").

**Ask.** `../grill/references/grilling.md` is the method: one subject each
round, until nothing small needs is open. Say what the code does today beside
each question, and name the source a recommendation rests on, or that it rests
on none.

Read the README for the shape of the domain too: something one party can claim
at a time, something that moves through stages, and any "within N hours" rule
each open a question. Every business rule it implies goes to `QUESTIONS.md`
for `grill`, which also owns the glossary.

## 4. Record

`references/record.md` and `references/record-templates.md` have the formats;
`references/adr.md` has the ADR. Write each answer as it arrives, once. Only
the owner accepts an ADR; until then it is `proposed`, with its question in
`QUESTIONS.md`. Do not copy a `proposed` choice into a second unit before the
owner answers it — ask first so it cannot harden into convention by default.

## 5. Build the checks

One rule at a time, as `references/checks.md` says: pick the highest level
that holds it, wire it into the one check command, then see it fail on each
example and pass on the good one. Then the rule's row goes. Follow the "Run
locally" line once. Hooks, blocked actions (`references/hooks.md`) and
`CODEOWNERS` need the owner's yes; CI and branch protection for other agents are in `references/ci.md`.

## 6. Report

What was decided and by whom (code, request, owner, proposed); per rule, what
holds it and the red line it was seen to print, or that nothing does;
contradictions; what is still open, with the table of tools whole when the
owner has not answered it; and anything that needs the owner's yes
(a CI change, a hook, a blocked action). Never "all good" without the
rule-by-rule lines.
Name what this skill does not decide and who should: business rules and terms
(`grill`), visual aesthetics, deploy, infra, monitoring and cost.
