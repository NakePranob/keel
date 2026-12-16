# The record

What `govern` writes, and who may change it. Read this when you record a
decision or set up `AGENTS.md`. There are three places, all plain Markdown:

- `AGENTS.md`: what an agent must know before it edits, and nothing else;
- `docs/adr/`: why a decision was made, for the few that need a reason kept
  (`adr.md` beside this file: when to write one, how, and what to do when it
  changes);
- `QUESTIONS.md`: what still waits for the owner.

The checks themselves live in the project's own lint config, types and tests.
keel adds no config file, script or folder of its own.

## One home for each fact

A fact written twice will one day say two things, and the reader cannot tell
which is true. Each kind has one home; everywhere else links to it.

| To know | The home |
|---|---|
| what the app does now | the code and its tests |
| what a feature must do, until it is built | its spec in `docs/specs/` |
| what nobody may do | the check; a Rules row when no check holds it |
| why it is so | the ADR, or the row's Why |
| what a word means | the glossary: `GLOSSARY.md`, or `CONTEXT.md` where the project has that one; one file, never both |
| what work is left | the issues, or the spec's `Plan` table, never both |

Before writing a fact, look for it. Found → link to it, or change it there.
Two places already disagree → the home above is right, the other gets fixed or
deleted, and the report says so.

A spec marked `built` is a record of what was decided that day, not of the app:
where the code and its tests differ from it, they are right. Never update one to
match later work; when a new spec takes over, the old one's status becomes
`replaced by <file>`.

## Where a decision goes

Ask: if nobody writes this down, will an agent get it wrong, and will anything
tell it?

| The decision | Goes |
|---|---|
| the code already shows it | nowhere |
| a check holds it | the check: its message says what to do instead, a comment beside it names the reason or the ADR |
| an agent can break it and nothing complains | one row in Rules |
| it takes more than a line to explain (auth, error handling) | its own file, `docs/<topic>.md`, and one line under Read first: "Before changing auth: `docs/auth.md`" |

Whether its reason also gets an ADR is a separate question: `adr.md`.

`AGENTS.md` is loaded in every session, so each line costs every task. Put a
line in the `AGENTS.md` of the folder it is about, and only what is true
everywhere in the root one. Keep each file under about 150 lines; over that,
move explanations out and delete rows a check now holds, before adding.

## `AGENTS.md`: Structure and Rules

Every skill reads these two sections, so keep their headings, even when Rules
says only "None: the check holds them all".

```markdown
## Structure

- Unit: a feature, `src/features/<name>/`, entered only through its `index.ts`
- Copy a new one from: `src/features/catalog/`
- Shared code: `src/shared/`. Search it before writing a helper or component.
- Wiring: `src/wiring.ts`
- Check: `npm run check` (CI runs the same command)
- Run locally: `npm run dev`, needs `.env` from `.env.example`

## Rules

What the check does not catch. It prints the rest.

| Rule | Why | Checked by |
|---|---|---|
| A new order status needs the owner's decision first | ADR 0004 | review |
| A list says why it is empty | users took a filter for lost data | review |
| `unit-shape`: a feature has only the folders catalog has | ADR 0002 | not yet: no one has broken it; look again 2027-03 |
```

The last column has one of two values:

- **review**: no tool can see it. `build-unit` and `review` read these rows
  against the diff.
- **not yet: <why>**: a tool could see it and nothing does. Add
  `look again <YYYY-MM>` when the owner chose to wait.

When a check comes to hold a rule, and has been seen failing (`checks.md`,
"See it fail"), delete the row and add `Held by: <file>` to its ADR if it has
one. Why is an ADR number, or a few of the owner's own words when the
rule has no ADR. No reason given → `owner's choice`; read from the code →
`the code does it (<file>)`. Never a reason nobody gave. A rule the
owner has not accepted also says `proposed`, with its question in
`QUESTIONS.md`.

**Exceptions** stay where the tool reads them: the lint suppression on the
offending line, or the tool's own ignore list. Each says why and until when:
`-- ADR 0007, until 2027-03`. Only the owner grants one.

In a monorepo each independently built half has its own `AGENTS.md` with these
sections, and a `CLAUDE.md` beside it holding `@AGENTS.md`. What the halves
share (error body, money, ids, time, commit format) is decided once, in the
root `AGENTS.md`, which also maps which half reads which file.

## `QUESTIONS.md`

Each open question with at least two options, their costs and a
recommendation, and what was done meanwhile. A question about one feature that
has a spec is in that spec, under `Not settled`, and not here. A last section,
`Later`, has one line per topic nothing needs yet, with what makes it due.
Remove a question when its answer is recorded.

## `AGENTS.md`: Guidance

After the Rules, these lines adapted to the project's words:

```text
Start a session: read QUESTIONS.md, any file in docs/specs/ not marked built,
and the newest in docs/audit/.
A decision the record does not make: picture it shipped and in use for a month,
then found wrong. If one later commit could not put everything right, or you
cannot tell, stop and ask through the govern skill. Otherwise take the
narrowest choice, comment it, and list it in the report.
Before editing a unit, read the Rules above. Before changing a decision,
read its ADR (file names in docs/adr/ say what was decided).
Each fact has one home: code and tests say what the app does, a check or a row
what nobody may do, an ADR why. Link to it; do not write it again.
A decision that changed, even in part, gets a new ADR that reads whole; the old
file is deleted and every mention repointed in the same commit. Never a note on
the old one. The govern skill does this.
Never loosen a check, a lint config or a rule to get green.
```

Name skills plainly so every agent finds them; add the Claude Code form
(`/keel:build-unit`) beside it only when the project uses Claude Code. Point to
the ADRs; do not restate them. An `AGENTS.md` a generator wrote may make
claims; keep only what is true. Claude Code reads `CLAUDE.md`, not
`AGENTS.md`: beside every `AGENTS.md`, nested ones too, there is a `CLAUDE.md`
holding `@AGENTS.md`; create the missing ones and say so in the report.

## `AGENTS.md`: Flows

Skills are picked by guess, one at a time; nothing makes an agent finish the
sequence. Add a "Flows" block under the guidance so the sequence and its
branches are in the file the agent always loads, adapted to the project:

```text
Flows. Copy the matching flow into your task list before starting; keep a
skipped step in the list with the reason. Open each skill's SKILL.md when
its step starts; do not act on this summary of it. Go on to the next step
without being asked; stop only where a skill needs the owner's answer. A new
message that changes the list keeps the steps still owed: asked to commit or
open a PR, do the review first if it is owed.
review is owed unless the last step of build-unit says this change needs none.

Feature: grill → build-unit → check → review. The review of the last piece
  marks the spec built.
  tickets between grill and build-unit when the work spans more than one
  session, has a step that needs the owner, or the owner asks for a plan.
  docs/specs/ already has an accepted file for it, not marked built: start at
  build-unit (its next startable ticket, if it was cut into tickets).
  Needs a build decision the record does not make (layout, errors, a
  shared contract): govern (one point) first.
Change the request, an accepted spec or an ADR states in full, so nothing
  about what it must do is left to ask: build-unit → check → review.
Bug: build-unit (bug path: failing reproduction first) → check → review.
  The same mistake before (a revert, an earlier fix), or a `not yet` rule
  broken: correct instead.
Several pieces waiting: parallel; each piece then takes its own flow here.
Same behaviour, better structure: refactor → check.
Drift or a check that flags old code: audit → build-unit, refactor or govern.
How the code is built, set up or changed: govern.
```

Branch on a fact the agent can check (sessions, a decision in the record, a
revert in history, an accepted spec not yet built), not on how big the work
feels. When a change needs no review is written in `build-unit` only. Every
step is a keel skill and lands its result in this record (ADRs, the Rules
table, the glossary, `docs/specs/`). Other installed skills are sources of
stack knowledge (`sources.md`), never owners of a step.

## `AGENTS.md`: Read first

One line per place, saying when to read it, not only what it holds: the
glossary, a topic file ("Before changing auth: `docs/auth.md`"), other agent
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
