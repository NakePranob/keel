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
| the code already shows it, and no question about it is open | nowhere |
| a check holds it | the check: its message says what to do instead, a comment beside it names the reason or the ADR |
| an agent can break it and nothing complains | one row in Rules |
| it takes more than a line to explain (auth, error handling) | its own file, `docs/<topic>.md`, and one line under Read first: "Before changing auth: `docs/auth.md`" |

Whether its reason also gets an ADR is a separate question: `adr.md`.

## What counts as agreed

Write that something is agreed, decided or accepted only when you can quote the
owner's answer to that very question. A yes covers what the message asked and
nothing beside it; an answer put off is not one. Record it, with who and when,
as it arrives: later there may be only a summary left to quote.

What the code did before anyone asked is a fact, written as one ("the code does
this"). Code written while the question was open settles nothing.

Everything you chose yourself says `proposed`, and its question stays in
`QUESTIONS.md` until the owner answers. Rewording or moving a line never turns
one into the other.

`AGENTS.md` is loaded in every session, so each line costs every task. Put a
line in the `AGENTS.md` of the folder it is about, and only what is true
everywhere in the root one. Keep each file under about 150 lines; over that,
move explanations out and delete rows a check now holds, before adding.

## `AGENTS.md`: Structure, Rules, Guidance, and Flows

Copy-paste templates live in `references/record-templates.md`. Key rules:

- Keep the `## Structure` and `## Rules` headings in every `AGENTS.md` (even
  when Rules says only "None: the check holds them all").
- The last column of Rules is **`review`** (no tool can see it) or **`not yet:
  <why>`** (a tool could see it and nothing does; add `look again <YYYY-MM>`
  when the owner chose to wait).
- Delete a row only after a check holding it has been seen failing (`checks.md`,
  "See it fail"), and add `Held by: <file>` to its ADR if it has one.
- **Why** is an ADR name, or a few of the owner's own words; never a reason
  nobody gave. Unaccepted rules also say `proposed`, with the question in
  `QUESTIONS.md`.
- **Exceptions** stay beside the offending line or in the tool's ignore list,
  with why and until when (`-- ADR <name>, until YYYY-MM`). Only the owner
  grants one.
- In a monorepo, each independently built half has its own `AGENTS.md` and a
  sibling `CLAUDE.md` holding `@AGENTS.md`; shared contracts live in the root.
- Claude Code reads `CLAUDE.md`, not `AGENTS.md`: keep a sibling `CLAUDE.md`
  holding `@AGENTS.md` beside every `AGENTS.md`.
- Flows hold what this project does its own way, never the order of the skills:
  each skill names its next step. A copied order in an older record comes out
  once every line of it is either in a skill or under `Here:`. Other installed
  skills are sources of stack knowledge (`sources.md`), never owners of a step.

## `QUESTIONS.md`

The `Covered` line comes first: each part, the packs scanned for it, and when. A
part it does not name was never scanned, so setup writes the file even when
nothing is open.

Then each open question with at least two options, their costs and a
recommendation, what was done meanwhile, and the work it blocks: whatever would
settle it by being built. That work begins by asking it. A question about one
feature that has a spec is in that spec, under `Not settled`, and not here. A
last section, `Later`, holds only what nothing known needs yet: one line per
thing that would make topics due, naming them. Remove a question when its answer
is recorded.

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
