# Record and guidance

The files `govern` writes, and who may change them. Read this when you
are recording decisions or setting up `AGENTS.md`, not before.

## ADRs — `docs/adr/`

Number after the highest that exists; this is the same log `grill` writes
business rules to, never a second one. One short paragraph: context, decision, why.

- `Status: proposed|accepted`. Only the owner's own answer makes it accepted.
- `Decided-by: <who>, <YYYY-MM-DD>` on an accepted ADR, written only from
  that answer. An agent never accepts its own recommendation; prove.py fails
  an enforced rule whose ADR lacks this line.
- `Rules: <ids>` naming the rule entries it decides, or `Rules: none` and why
  for a decision no check holds. Each rule points back with `adr`; prove.py fails
  a line that names a missing rule, and notes a rule its ADR does not list.
- `Not checked: <decision> — <who holds it>` for each part no tool can see
  (review, a named test, the host's settings). It is the only place that part
  is recorded: no `rules.json` entry, so nothing suggests a check exists.
  build-unit and review read these lines against the diff.
- `Tools: <name> <version>, checked <YYYY-MM-DD> from <source>` when the
  decision rests on a tool.

## `rules.json`

The machine-readable form: `references/rules-format.md`. One entry per
decision a check holds or should hold. Every rule names its ADR and has a
`status`: `enforced` (its ADR is accepted by the owner, and the ADR says what
called for it), `candidate` (not yet the owner's; `proposed` when it is a
question) or `off` (with the reason). `rules-format.md` defines each and the
probe/exam rules.

## `AGENTS.md` — Guidance

A short section saying where units go, that `<check command>` must pass, and
these lines adapted to the project's words:

```text
Add a unit, change one even slightly, or fix a bug in one: the build-unit skill.
Restructure code without changing what it does: the refactor skill.
Decide what a feature must do, its business rules and terms: the grill skill.
Plan a decided feature into tickets: the spec skill.
Check finished work (the diff against the rules and the feature file, and
the feature run for real): the review skill.
Set up or change how code is built, or re-prove the checks: the govern skill.
The same mistake a second time: the correct skill.
Start a session: read QUESTIONS.md and the newest file in docs/specs/ and
docs/audit/, then run `python3 .conventions/prove.py --verify --root .`,
which also prints every date that is due.
A decision the record does not make: stop and ask through the govern
skill, never decide it in code.
Before writing a helper or component, search the shared places for one.
Before editing a unit, read .conventions/rules.json and the ADRs it names.
```

Name skills plainly so every agent finds them; add the Claude Code form
(`/keel:build-unit`) beside it only when the project uses Claude Code. Point to
the ADRs; do not restate them. Add a "Run locally" line. An `AGENTS.md` a
generator wrote may make claims; keep only what is true. Claude Code reads
`CLAUDE.md`, not `AGENTS.md`: if there is no `CLAUDE.md`, create one holding
`@AGENTS.md` and say so in the report.

## `AGENTS.md` — Flows

Skills are picked by guess, one at a time; nothing makes an agent finish the
sequence. Add a "Flows" block under the guidance so the sequence and its
branches are in the file the agent always loads, adapted to the project:

```text
Flows. Copy the matching flow into your task list before starting; keep a
skipped step in the list with the reason. Open each skill's SKILL.md when
its step starts; do not act on this summary of it.

Feature: grill → build-unit → check → review.
  spec between grill and build-unit when the work spans more than one
  session, has a step that needs the owner (money, data deletion, a
  schema), or the owner asks for a plan.
  docs/specs/ already has an accepted file for it: start at build-unit
  (its next startable ticket, if it has a plan).
  One behaviour that an accepted spec, ADR or the request fully states
  (who, the rule, the refusal): build-unit → check → review.
  Needs a build decision the record does not make (layout, errors, a
  shared contract): govern (one point) first.
Small change (one function, field or rule, no new decision):
  build-unit → check. review only when a user can see it.
Bug: build-unit (bug path: failing reproduction first) → check → review.
  The same mistake before (a revert, an earlier fix): correct instead.
Drift or a check that flags old code: audit → refactor or govern.
```

Branch on a fact the agent can check (sessions, a decision in the record, a
revert in history, an accepted file in `docs/specs/`), not on how big the
work feels. Every step is a keel skill and lands its result in this record
(ADRs, `rules.json`, `GLOSSARY.md`, `docs/specs/`). Other installed skills
are sources of stack knowledge (`sources.md`), never owners of a step.

## Read first

In the same section, list every place that holds a decision an agent must
read before working, each with one line on what it holds: the glossary, the
ADR log, each `.conventions/`, other agent docs, spec folders. Add each
skill `sources.md` recorded, with the topic it owns and the line "where it
disagrees with `.conventions/`, the record wins". List only paths that
exist; never point to a file that is not there.

## Who may change the record

An agent that can edit a rule, its probes and `coverage.json` in one PR can
loosen it with CI still green. Propose a `CODEOWNERS` entry (or the host's
equivalent) that puts the owner on `.conventions/` (templates and their
`.md` manifests included), `docs/adr/`, `AGENTS.md`, `CLAUDE.md` and agent
config (`.claude/`, `.cursor/`), plus branch protection that requires that
review. It needs the owner's yes, so list it in the report. The
`PreToolUse` hook in `checks.md` holds the same paths while an agent works.

The Guidance section also says: units are added and changed without touching
these paths; a change there goes through the govern skill.

## Monorepo

One `.conventions/` per independently built half (`api/`, `web/`, `mobile/`).
What the halves share (error body, money, ids, time) is decided once at the
root and each half points to it. The root also holds `interview.md`,
`QUESTIONS.md`, the `prove.py` copy, and a `.conventions/rules.json` of its
own for what belongs to no half (commit format, root layout). Root
`AGENTS.md` holds only the map of which half reads which `AGENTS.md` and
where the shared ADRs are; each half's `AGENTS.md` holds its own Guidance,
with a `CLAUDE.md` beside it holding `@AGENTS.md`.
