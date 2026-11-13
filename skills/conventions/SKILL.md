---
name: conventions
description: >-
  Agree how a software project is built, with its owner, once: what a unit is
  and where it lives, which units may use which, the contracts every unit
  shares (errors, money, time, ids, auth), templates for new units, and the
  checks that hold all of it in CI, each proven to fail on a real violation.
  Works for any language, framework or project type (API, web, mobile, worker,
  CLI, monorepo); reads the stack from the project instead of assuming one.
  Use when starting a project, adopting one that has no `.conventions/`, when
  someone wants to change or add a convention, when they want lint or
  architecture rules that stop one module or feature importing another's
  internals, or when existing checks in `.conventions/` need to be re-proven
  or re-checked after an upgrade — "วาง convention", "ตั้ง architecture",
  "ล็อกโครงสร้าง", "ทำ lint กัน import ข้าม feature", "พิสูจน์ว่า check จับได้จริง",
  "เปลี่ยน error format", "set up conventions for this repo", "agents keep
  putting files in the wrong place", "re-prove the boundary checks". Not for
  adding a unit (add-unit) or changing one (change-unit).
---

# Conventions

Every unit written later copies whatever it reads first, so an unrecorded or
contradictory convention gets copied a dozen times before anyone notices. This
skill makes each convention a decision the owner takes once, records it where
people and agents read it, and installs a check that fails in CI — then proves
the check fails on a real violation, because a check nobody has seen fail may
be checking nothing.

The skill knows how to ask, how to record and how to prove. It does not know
the project's language, layout or tools: those come from the project and the
owner. Anything this file or a pack says about a tool is a hint, not a fact;
check the real thing before relying on it.

## 0. Is there already a record?

- `.conventions/rules.json` exists → the project has decided. Do not
  interview again. A change request goes to "Changing a convention" below; a
  request to re-prove runs `scripts/prove.py`.
- `.conventions/interview.md` exists → an earlier session stopped part-way.
  Resume from it; do not re-ask what it records as answered.
- A monorepo: one `.conventions/` per independently built half (`api/`,
  `web/`, `mobile/`). What the halves share (error body, money, ids, time) is
  decided once at the root and each half points to it.

## 1. Read

Read, before asking anything: the request itself; `AGENTS.md`/`CLAUDE.md`;
`CONTEXT.md` and `docs/adr/` (a domain glossary and decisions may already
exist — from grill-with-docs/domain-modeling or by hand — and what they decide
is not asked again); README, lint and build config, CI files, the dependency
manifest, and enough of the code to see how units are actually built. Note
where the code does one thing two ways: an agent copies whichever side it
reads first, so these contradictions matter more than anything else here.

On a project with no code, note what the request already decides (language,
framework, database) so it is not asked again.

## 2. Confirm the structure in one message

From what you read, state the structure as you see it, in one message the
owner can answer with "yes" or by correcting a line:

- what a unit is here and where units live (`services/<name>`,
  `app/(routes)/<route>`, `feature/<name>`), where shared code, wiring,
  migrations and tests live;
- which unit may use which, and through what (a public file, a port, nothing);
- the check command the project already has (`make check`, `npm run lint &&
  npm test`, `./gradlew check`), or that it has none;
- for each boundary, one file that must be refused and one that must pass —
  concrete paths and contents. These become the probes in step 6, so they are
  fixed by the owner now, before any check exists: the agent that writes a
  check does not also get to write the exam for it.

Ask a structure question on its own only where the code does two things, or
where there is no code to read. Never create a directory the project does not
have just because an example elsewhere uses it.

## 3. Ask what the code does not answer

List the decisions every later unit will depend on — ask of each "if this is
not agreed now, will the second unit differ from the first?". Check the list
against the packs that apply (`references/packs/<type>.md`: `api`, `web`,
`mobile`, `worker`, plus `common` always), so nothing usual is forgotten. A
pack is a list of questions, never answers. A pack item that does not apply
goes under `notApplicable` with the reason, unasked.

Read the README for the shape of the domain, not just the stack: a thing that
can be claimed by one party at a time (a slot, a seat, stock, a username)
makes "invariants the database must hold" a question; a thing that moves
through stages (booked, cancelled, shipped) makes "state" and "deleting" one;
any rule about "within N hours" or "today" makes "time" and its injectable
clock one. These are where the second unit differs from the first, so they are
asked even when the owner has not mentioned them.

For each open decision, one question at a time, waiting for the answer (the
next question often depends on it):

- what the code does today;
- the options — at least two, each with what it costs later;
- your recommendation first, with its reason.

A question without options and a recommendation is a form, not a decision.
Before recommending a tool, version or default, check it against the real
thing (`--version`, `--help`, release notes, official docs); if it cannot be
run here, use its official docs and name the source. Where the owner keeps
existing code that breaks a new rule, record it as an exception, not a
rewrite. Write each answer to `.conventions/interview.md` as it is given.

If the owner is unreachable, append each question (options and
recommendation) to `QUESTIONS.md`, continue as if the recommendation was
accepted, and leave that decision `proposed`. A topic you could not
recommend on at all goes in `rules.json` as `open`, not `notApplicable`.

When a term is ambiguous ("account" = customer or user?), that is a domain
question, not a convention: suggest grill-with-docs, or resolve it with the
owner and leave `CONTEXT.md` to domain-modeling. This skill never writes
`CONTEXT.md`.

## 4. Record

- **ADRs** in `docs/adr/`, numbered after the highest that exists — the same
  log domain-modeling uses, never a second one. One short paragraph: context,
  decision, why. Add `Status: proposed|accepted` and, when the decision rests
  on a tool, `Tools: <name> <version>, checked <YYYY-MM-DD> from <source>`.
- **`.conventions/rules.json`**: the machine-readable form, in
  `references/rules-format.md`. Every rule names its ADR, and every decision
  an ADR makes has an entry: enforced, `deferred` (decided to wait, with what
  makes it due), `proseOnly` (no check can see it, with why), `notApplicable`
  or `open`. Never leave a decision only in an ADR's prose.
- **Guidance**: a short section in `AGENTS.md` saying where units go, that
  `<check command>` must pass, and — the agent only reads what is loaded, and
  skills are chosen by guess — these lines, adapted to the project's words:
  "Add a unit: `/keel:add-unit`. Change a unit, even slightly:
  `/keel:change-unit`. Before editing a unit, read `.conventions/rules.json`
  and the ADRs it names." Point to the ADRs; do not restate them. Claude Code
  reads `CLAUDE.md`, not `AGENTS.md`: if there is no `CLAUDE.md`, create one
  holding `@AGENTS.md` and say so in the report.
- **Read first**: in the same section, list every place step 1 found that
  holds a decision an agent must read before working, each with one line on
  what it holds and where it was found — the glossary, the ADR log, each
  `.conventions/`, other agent docs, spec folders. List only paths that exist;
  never point to a file that is not there. In a monorepo, root `AGENTS.md`
  holds only this map (which half reads which `AGENTS.md`, where the shared
  ADRs are); each half's `AGENTS.md` holds its own Guidance, with a
  `CLAUDE.md` beside it holding `@AGENTS.md`, since a nested `CLAUDE.md` loads
  only when the agent works in that folder.

## 5. Build the checks

For each rule, pick the enforcer by the first rung that holds:

1. a tool the project already runs (its linter, its test runner);
2. what the language or build already enforces (Go `internal/`, Gradle or
   SPM module dependencies, TypeScript project references, database schemas
   and grants);
3. a maintained, widely used tool for this ecosystem — read its current docs
   first, write its config from those, record version and docs URL;
4. a short test in the project's own test runner, with no new dependency.

Some rules have no off-the-shelf tool anywhere (which module owns which
table, a tenant filter on every query, migration pairs); a short test is
normal for those. Every check prints the rule id and the offending file when
it fails, so a failure leads back to the decision. Wire it all into the one
check command CI already runs; if there is none, add one and tell the owner.

Templates (`.conventions/templates/<name>/`) are copied from the best real
unit, and the check builds and tests them like any code, so a template that
stops compiling fails CI. Hints per ecosystem: `references/tool-hints.md`.

## 6. Prove

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/prove.py --root .
```

It copies the project to a scratch directory and, for every rule: the clean
tree passes; each violation file from step 2 makes the check fail naming the
rule id and the file; each legal file passes. A rule with no violation needs
a `notApplicable`, `deferred` or `proseOnly` reason or an `open` question.
When a rule rests on data rather than imports (a table that must never be
deleted from, a column every query filters on), a short test over the code or
schema is the check, and its probe is the offending line. It writes `.conventions/coverage.json`; add
`prove.py --verify` to CI (copy the script into the project, e.g.
`.conventions/prove.py`) so dropping or loosening a rule shows up as a diff.

A probe that is not caught means the check is wrong, not the probe: fix the
check and run again. Also try one disguised violation per boundary (an
aliased import, SQL built from a string) and add it to `violation` if it
slips through and gets fixed. Never weaken a probe to make it pass.

## 7. Report

What was decided (by whom: the code, the request, the owner, or proposed),
what enforces each rule and the prove result, the contradictions found, what
is still open, and anything that needs the owner's yes (a CI change, a hook).

## Changing a convention

A new ADR that supersedes the old; update `rules.json` (and its probes),
the enforcer, the templates and the guidance; run `prove.py`; then list the
existing units that now break the rule and ask whether to fix them now or
record them as exceptions. Never edit a rule's probes and its check in the
same step without the owner seeing the new probes first.
