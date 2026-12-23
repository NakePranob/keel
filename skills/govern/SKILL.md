---
name: govern
description: >-
  Use BEFORE adding, recording or changing any rule or convention for how the
  project is built (layout, imports, shared contracts, naming, UI-token
  boundaries) and before editing AGENTS.md, an ADR or a check. Agrees it with
  the owner, records it, and holds it with checks seen failing. Also the first
  step in a project with no keel record: "set up keel", "init". Also to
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

| Situation | Do |
|---|---|
| `AGENTS.md` has no `## Rules` | **Setup** — read `references/setup.md` (and `references/brownfield.md` if the repo is chaotic/already red). If `QUESTIONS.md` shows a stopped setup, continue from its open questions. |
| The record exists, a rule changes | **Revise** below. |
| The repo holds several apps or packages | Read `references/monorepo.md` first, then Setup per package. |
| One point is undecided (from `build-unit`, `audit`) | **Point** below. |
| A check's tool was upgraded, or a check is doubted | **See it fail again** below. |

A project with a record is revised, not interviewed again.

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
example. Report rule by rule.

## Point (one open decision)

`build-unit` or `audit` hit a decision the record does not make.
`references/deciding.md` holds the steps; `references/escalation.md` has the
test for when to stop and ask. Decide one point, not the pack around it.

## Rules of thumb

- A rule leaves the Rules table only when a check holding it was seen failing.
- A line in `AGENTS.md` is there because an agent would get it wrong and
  nothing would say so.
- A maintained linter before a home-made test.
- Never create a directory the project does not have (except a brownfield
  clean zone approved by the owner in `references/brownfield.md`).
- Visual **aesthetics** (palette, font, layout rhythm) are out of scope; token
  and UI-primitive **usage boundaries** are enforceable rules.
- Quick is the default on existing code, small on a new project.
- Talk to the owner in their words: "a file the check must refuse".

## Done when

- [ ] `AGENTS.md` has Structure, Rules, Guidance, and Flows (under ~150 lines).
- [ ] Every row says why and is `review` or `not yet` with the reason; every
      rule without a row has a check that was seen failing.
- [ ] Every ADR written here passes the three questions in `references/adr.md`,
      holds one decision, and nothing in `docs/adr/` has stopped being true.
- [ ] No planted file is left (`git status`), and the check is green.
- [ ] The report lists what is open and what still needs the owner's yes.
