# `AGENTS.md` Templates

Copy and adapt these sections into the project's `AGENTS.md`. Read
`references/record.md` for placement and Rules column policy.

## Structure and Rules

Every skill reads these two headings, so keep them even when Rules says only
"None: the check holds them all".

```markdown
## Structure

- Unit: a feature, `src/features/<name>/`, entered only through its `index.ts`
- Copy a new one from: `src/features/catalog/`
- Shared code: `src/shared/`. Search it before writing a helper or component.
- Legacy (frozen): *(optional — brownfield only; `references/brownfield.md`)*
- Wiring: `src/wiring.ts`
- Check: `npm run check` (CI runs the same command)
- Run locally: `npm run dev`, needs `.env` from `.env.example`

## Rules

What the check does not catch. It prints the rest.

| Rule | Why | Checked by |
|---|---|---|
| A new order status needs the owner's decision first | ADR 2026-12-01-order-status | review |
| A list says why it is empty | users took a filter for lost data | review |
| `unit-shape`: a feature has only the folders catalog has | ADR 2026-12-01-feature-shape | not yet: no one has broken it; look again 2027-03 |
```

## Guidance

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

## Flows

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
Change the request, an accepted spec or an ADR states in full: build-unit →
  check → review.
Bug: build-unit (bug path: failing reproduction first) → check → review.
  The same mistake before (a revert, an earlier fix), or a `not yet` rule
  broken: correct instead.
Queue of settled tickets (sequential, 1 commit each): goal.
Several independent pieces (concurrent worktrees): parallel.
Same behaviour, better structure: refactor → check.
Drift or a check that flags old code: audit → build-unit, refactor or govern.
Dependency/tool upgrade: branch → upgrade → check → govern (See it fail again)
  → review.
How the code is built, set up or changed: govern.
```
