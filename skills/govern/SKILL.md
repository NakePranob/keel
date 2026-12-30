---
name: govern
description: >-
  Use BEFORE adding, recording or changing any rule or convention for how the
  project is built (layout, imports, shared contracts, naming, UI-token
  boundaries), before choosing the framework, libraries or tools it is built
  with, and before editing AGENTS.md, an ADR or a check. Agrees it with
  the owner, records it, and holds it with checks seen failing. Also the first
  step in a project with no keel record ("set up keel", "init"), and before the
  first code of a new app, package or stack in a project that has one. Also to
  re-prove that a lint rule or boundary check still fails on a violation (after
  a tool upgrade, or when doubted) and to add one to CI. What a feature must do
  is grill.
---

# Govern

Every unit written later copies whatever it reads first, so an unrecorded or
contradictory convention gets copied a dozen times before anyone notices.
This skill governs how code is built, not what a feature does (`grill`). It
makes each convention a decision the owner takes once, records it in
`AGENTS.md`, `docs/adr/`, and `QUESTIONS.md`, and holds it with the project's
own linter, types, and tests after seeing them fail on a real violation.

keel adds no config, script, or folder of its own.

**Not govern:** how the running system behaves (speed, logging, error handling
in production, secrets, safe migrations, dependency health) is `audit`'s
readiness pass (`../audit/references/readiness.md`). Govern records a rule
about it only when the owner makes a decision a check can hold (for example
"every handler logs through `logger`").

## Start here

Read the record before you act on the request: `## Rules` in `AGENTS.md` says
that someone recorded something, not that the record is whole.

The record comes before the code it is for. One request asks for both → first
write `AGENTS.md` and `QUESTIONS.md`, the table of tools included, and show the
owner what waits for them; then the first code file, built from that record. A
record written after the code only describes it.

| Situation | Do |
|---|---|
| `AGENTS.md` has no `## Rules`, or its Structure does not describe the part of the project this request is about | **Setup** of that part — read `references/setup.md` (and `references/brownfield.md` if the repo is chaotic/already red). If `QUESTIONS.md` shows a stopped setup, continue from its open questions. |
| The owner asks what is missing or undecided | **Complete** below. |
| A rule is added or changes | **Revise** below. |
| What to build with, or whether a library or tool would help | `references/choosing-tools.md`, then record the answer (`references/record.md`). |
| The repo holds several apps or packages | Read `references/monorepo.md` first, then Setup per package. |
| One point is undecided (from `build-unit`, `audit`) | **Point** below. |
| A check's tool was upgraded, or a check is doubted | **See it fail again** below. |
| A check is added to CI, hooks, or branch protection | Read `references/ci.md` (all agents / GitHub) and `references/hooks.md` (Claude Code hooks, with the owner's yes). |
| Writing or fixing a tool config or structure check | Read `references/checks.md`, `references/structure-checks.md`, and `references/tool-hints.md`. |

What the record settles is not asked again. Asked for one rule or one point →
do only that.

## Complete (a record with gaps)

A record written on the way to something smaller holds that work's rules and
nothing else, and every later run takes it for whole.

1. Do what was asked first, unless it rests on a gap.
2. Add what needs no decision: Guidance and Flows
   (`references/record-templates.md`), and `QUESTIONS.md` from the scan in
   `references/setup.md` step 3.
3. Ask for the missing Structure lines in one message, with the table of
   `references/choosing-tools.md` for the jobs that nothing fills. No interview.
4. Hold the Rules rows against the last merged changes. A row that most of them
   broke is not a rule yet: ask whether to hold it or to change it.

The request was only a question → report the gaps, what each one blocks first,
and write nothing until the owner says so.

## Revise

1. Settle the examples with the owner, then change the check or the row, and
   the model unit; see the check fail (`references/checks.md`). If the old
   decision has an ADR, write a new whole one and delete it (`references/adr.md`,
   "When the decision changes"). Then search for the old rule's words: every
   other place that still states it is fixed or turned into a link.
2. List the existing units that now break the rule and ask: fix now (the
   `refactor` skill, one spec per rule) or grant exceptions. This skill does
   not rewrite units.

## See it fail again

After an upgrade or a move that can silence a check, or when someone doubts
one, run `references/checks.md` "See it fail" for the rules that tool holds. A
violation that passes means the check is wrong: fix the check, never the
example. Report rule by rule. An upgrade gets its own branch: upgrade, run the
check, prove these rules again, then `review`.

## Point (one open decision)

`build-unit` or `audit` hit a decision the record does not make.
`references/deciding.md` holds the steps; `references/escalation.md` has the
test for when to stop and ask. Decide one point, not the pack around it. The
first decision in a part Structure does not describe is never a Point: every
other topic of that part is open too, so it is Setup.

## Rules of thumb

- A rule leaves the Rules table only when a check holding it was seen failing.
- A line in `AGENTS.md` is there because an agent would get it wrong and
  nothing would say so.
- A maintained linter before a home-made test.
- Never create a directory the project does not have (except a brownfield
  clean zone approved by the owner in `references/brownfield.md`).
- Visual **aesthetics** (palette, font, layout rhythm) are out of scope; token
  and UI-primitive **usage boundaries** are enforceable rules.
- Quick is the default for a part that has code, small for one that has none,
  whatever the rest of the repo holds.
- Agreed means that the owner answered that question (`references/record.md`,
  "What counts as agreed").
- Talk to the owner in their words: "a file the check must refuse".

## Done when

The first three are the whole record: only Setup and Complete owe them.

- [ ] `AGENTS.md` has Structure, Rules, Guidance, and Flows (under ~150 lines).
- [ ] `QUESTIONS.md` names the packs scanned for each part, and every topic in
      them is settled by the code, answered by the owner, or listed there with
      what it blocks.
- [ ] Every job the known work repeats, up to its last unit, has a tool by
      name: installed, proposed, or written here on purpose. None says to choose
      later, and the report shows the table whole (`references/choosing-tools.md`).
- [ ] Nothing says agreed, decided or accepted without the owner's answer to
      that question; what you chose says `proposed`.
- [ ] Every row says why and is `review` or `not yet` with the reason; every
      rule without a row has a check that was seen failing.
- [ ] Every ADR written here passes the three questions in `references/adr.md`,
      holds one decision, and nothing in `docs/adr/` has stopped being true.
- [ ] No planted file is left (`git status`), and the check is green.
- [ ] The report lists what is open and what still needs the owner's yes.
