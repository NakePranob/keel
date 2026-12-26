---
name: tickets
description: >-
  Cut a feature whose behaviour is settled into tickets, each built and
  reviewed on its own, in order, with who can do it, and keep them in the
  project's issue tracker or under the spec. Use to plan an implementation
  or break a feature, spec or decision into tickets, steps or issues before
  anyone codes. What the feature does, and its spec, is grill; building it
  is build-unit.
---

# Tickets

A spec says what must be true. It does not say what to build first or when a
piece is done. Tickets are that middle step, and they are thrown away when the
work is: the spec stays, the tickets close.

This skill does not ask about behaviour; that was `grill`'s. The one thing
it asks is whether the cut is right.

## 1. Read

The spec in `docs/specs/`, the Rules in `AGENTS.md`, the ADRs the work
touches, `GLOSSARY.md` (or `CONTEXT.md`), `QUESTIONS.md`, the other specs not
yet `built` (two features must not contradict each other), and the units the
work touches with their tests.

- No spec, but an accepted ADR or a request that states who, the rule and the
  refusal → write the spec from that source with
  `../grill/references/spec-template.md`, and cite it.
- Behaviour not decided anywhere → stop and offer `grill`; a plan over a
  guess plans the guess. The same for a `Not settled` line a ticket would have
  to settle: the ticket waits for the answer, the others go on.
- The spec is `proposed` → plan it only on the owner's word. It is `built` →
  it is history: new behaviour goes to `grill`.
- No Rules recorded → say so and offer `govern`; tickets then name no
  rules to keep.
- The spec shows work that several tickets repeat and nothing installed does →
  `govern` before the cut (`../govern/references/choosing-tools.md`): chosen now
  it changes no code, chosen at the ticket that needs it, it may.

Never change a rule of the spec here: that is a change of decision and goes
back to `grill`. A question the cut turns up is added to the spec's
`Not settled`, with your recommendation, and nowhere else: the ticket that
needs it says it waits, and tickets are gone when the work is done.

## 2. Where the tests enter

Pick one place per codebase area where a test can reach the behaviour
without the UI or the network: the one the project already tests through,
else the highest that sees it (a route handler, a use case, a command), and
name one existing test that enters there. A new entry point is a shared
decision: hand it to `govern`.

## 3. Cut

A ticket is one behaviour through every layer it needs (code, migration, test,
wiring), sized to finish in one sitting. What fits in one ticket needs no
cutting: say so and hand the spec to `build-unit`.

| # | Ticket | Rules | After | Who | Done |
|---|---|---|---|---|---|
| T1 | <one behaviour> | 1, 2 | – | agent | – |
| T2 | <one behaviour> | 3 | T1 | owner: <why> | – |

- **Rules** — the rule numbers it closes; every rule is closed by one.
  `build-unit` names a failing test after each rule's example first. A ticket
  that closes none (a migration, a setup step) says instead what will show it
  is done: something a person or a command can see, not "works".
- **After** — the tickets that must land first, or `–`. Order by this, not
  by layer; a rename or schema change every later ticket needs goes first (for
  online DB/wire changes, cut separate expand → backfill → contract tickets
  across deploy boundaries). A ticket that would leave the app breaking a rule
  until a later one lands says so, or waits for it.
- **Who** — `agent` when an agent can take it to a green check alone; `owner:
  <why>` when it needs a person during the work: something only they hold or
  may judge, or a step a later commit could not take back. An agent never
  starts an `owner` ticket until the owner says go.
- **Done** — `–`; `build-unit` writes the date when the ticket's check is green.

A wide rename is expand → migrate in batches → contract, handed to
`refactor`.

## 4. Where they live

One place, because a status kept twice goes out of step:

1. what the project says (`AGENTS.md`);
2. else the host's issues, when the project already uses them
   (`gh issue list --state all --limit 5` is not empty);
3. else markdown tickets in `docs/issues/<YYYY-MM-DD>-<slug>.md`, or the
   table as a `## Plan` section at the end of the spec.

## 5. Confirm the cut

Show the table and ask one question: is each ticket the right size, the
order right, and each `agent` / `owner` right? Recommend yours. When the
tickets will be issues, the same message says on which repository, and that
anyone can read them if it is public: the owner's yes to it is the yes to open
them. Apply the corrections.

Owner unreachable → open nothing on the host. Write the table in the spec with
`Cut confirmed: not yet`, and hand over only `agent` tickets with nothing before
them.

**As a table**, the section starts with the rules and ADRs to keep, where the
tests enter, and `Cut confirmed: <owner, date>`.

**As `docs/issues/` markdown files**, one file per ticket with a minimal header:

```markdown
Status: open   <!-- open | blocked | done -->
After: –       <!-- comma-separated ticket IDs/files, or – -->
Who: agent     <!-- agent | owner: <why> -->
Spec: <path>   <!-- optional -->
Rules: <nums>  <!-- rule numbers it closes -->
Done when: <…> <!-- what will show it; only when it closes no rule -->
```

**As issues**, one per ticket in order, so `After` can name real numbers:

- the title is the behaviour; the body is a link to the spec, the rule numbers
  it closes (or what will show it is done), the rules and ADRs to keep, where
  the tests enter, and who does it. Point at a rule, do not copy it: the spec
  is its home.
- `After` is the host's own blocking link when it has one, else a
  `Blocked by #<n>` line. `owner` is a label, or a word in the title where
  labels do not stick.
- The spec gets one line, `Tickets: <link>`, and no table. It has to be on the
  host for the link to open: not pushed yet → say so before opening any.
- A security hole never goes in a public issue:
  `../audit/references/security.md` says where instead.

## 6. Hand off

The next ticket with nothing left before it goes to `build-unit`, with the spec
and the ticket. Two or more ready → offer `goal` (sequential end-to-end) or
`parallel` (concurrent worktrees after checking the code). Coding and closing
tickets happen in `build-unit`. When all are done, `review` checks the whole
against the spec, runs it, and marks the spec `built`.

## Report

The spec's path, where the tickets are, the table, what the owner changed, the
tickets that can start, and anything still open. Talk in the owner's words:
not seam.
