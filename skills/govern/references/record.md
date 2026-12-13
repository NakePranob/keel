# The record

What `govern` writes, and who may change it. Read this when you record a
decision or set up `AGENTS.md`. There are three places, all plain Markdown:

- `AGENTS.md`: how units are laid out, the rules, the order of the skills;
- `docs/adr/`: one decision per file, with the reason;
- `QUESTIONS.md`: what still waits for the owner.

The checks themselves live in the project's own lint config, types and tests.
keel adds no config file, script or folder of its own.

## `AGENTS.md`: Structure and Rules

Every skill reads these two sections, so keep their headings.

```markdown
## Structure

- Unit: a feature, `src/features/<name>/`
- Copy a new one from: `src/features/catalog/`
- Shared code: `src/shared/`. Search it before writing a helper or component.
- Wiring: `src/wiring.ts`
- Check: `npm run check` (CI runs the same command)
- Run locally: `npm run dev`, needs `.env` from `.env.example`

## Rules

| Rule | Why | Checked by |
|---|---|---|
| `public-surface`: another feature is entered only through its `index.ts` | ADR 0002 | `eslint.config.mjs` |
| `no-cycles`: no import path returns to its start | ADR 0002 | `.dependency-cruiser.cjs` |
| Cancelling keeps the order row | ADR 0004 | `orders.test.ts` |
| A list says why it is empty | ADR 0005 | review |
| `unit-shape`: a feature has only the folders catalog has | ADR 0002 | not yet: no one has broken it; look again 2027-03 |
```

The last column says who holds the rule, and only three things go there:

- **a file**: the lint config, type or test that fails when the rule is
  broken. Write it only after seeing that check fail (`checks.md`, "See it
  fail").
- **review**: no tool can see it. `build-unit` and `review` read these rows
  against the diff.
- **not yet: <why>**: a tool could see it and nothing does. Add
  `look again <YYYY-MM>` when the owner chose to wait.

Give a rule a short name when its check prints one. A rule the owner has not
accepted also says `proposed` in the last column (`not yet: proposed`, or
`eslint.config.mjs`, proposed), its ADR is `proposed`, and the question is in
`QUESTIONS.md`.

`AGENTS.md` is loaded in every session, so a row earns its place. Leave out
what the compiler or the framework already refuses. Past about twenty rows,
move the table to `docs/rules.md` and leave the link and the `review` rows.

**Exceptions** stay where the tool reads them: the lint suppression on the
offending line, or the tool's own ignore list. Each says why and until when:
`-- ADR 0007, until 2027-03`. Only the owner grants one.

In a monorepo each independently built half has its own `AGENTS.md` with these
sections, and a `CLAUDE.md` beside it holding `@AGENTS.md`. What the halves
share (error body, money, ids, time, commit format) is decided once, in the
root `AGENTS.md`, which also maps which half reads which file.

## ADRs: `docs/adr/`

Number after the highest that exists; this is the same log `grill` writes
business rules to, never a second one. One short paragraph: context, decision,
why. Say what called for it: a mistake, a reverted commit, a review comment,
or a choice made up front. Name the tool, its version and the docs page it
was set up from when the decision rests on one.

One status line: `Status: proposed`, or
`Status: accepted, <who>, <YYYY-MM-DD>`, written only from the owner's own
answer. An agent never accepts its own recommendation. Leave an ADR that was
there before keel as it is, whatever its format.

## `QUESTIONS.md`

Each open question with at least two options, their costs and a
recommendation, and what was done meanwhile. A last section, `Later`, has one
line per topic nothing needs yet, with what makes it due. Remove a question
when its answer is recorded.

## `AGENTS.md`: Guidance

After the Rules, these lines adapted to the project's words:

```text
Add a unit, change one even slightly, or fix a bug in one: the build-unit skill.
Restructure code without changing what it does: the refactor skill.
Decide what a feature must do, its business rules and terms: the grill skill.
Plan a decided feature into tickets: the spec skill.
Check finished work (the diff against the rules and the feature file, and
the feature run for real): the review skill.
Set up or change how code is built: the govern skill.
The same mistake a second time: the correct skill.
Start a session: read QUESTIONS.md and the newest file in docs/specs/ and
docs/audit/.
A decision the record does not make: stop and ask through the govern
skill, never decide it in code.
Before editing a unit, read the Rules above and the ADRs they name for it.
Never loosen a check, a lint config or a rule to get green.
```

Name skills plainly so every agent finds them; add the Claude Code form
(`/keel:build-unit`) beside it only when the project uses Claude Code. Point to
the ADRs; do not restate them. An `AGENTS.md` a generator wrote may make
claims; keep only what is true. Claude Code reads `CLAUDE.md`, not
`AGENTS.md`: if there is no `CLAUDE.md`, create one holding `@AGENTS.md` and
say so in the report.

## `AGENTS.md`: Flows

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
(ADRs, the Rules table, `GLOSSARY.md`, `docs/specs/`). Other installed skills
are sources of stack knowledge (`sources.md`), never owners of a step.

## `AGENTS.md`: Read first

List every place that holds a decision an agent must read before working,
each with one line on what it holds: the glossary, the ADR log, other agent
docs, spec folders. Add each skill `sources.md` recorded, with the topic it
owns and the line "where it disagrees with this file or an ADR, the record
wins". List only paths that exist.

## Who may change the record

An agent that can edit a rule and its check in one PR can loosen it with CI
still green. Propose a `CODEOWNERS` entry (or the host's equivalent) that puts
the owner on `AGENTS.md`, `CLAUDE.md`, `docs/adr/`, the lint and boundary
configs, the structure tests, and agent config (`.claude/`, `.cursor/`), plus
branch protection that requires that review. It needs the owner's yes, so list
it in the report. The `PreToolUse` hook in `checks.md` holds the same paths
while an agent works.
