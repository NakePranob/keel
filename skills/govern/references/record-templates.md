# Record templates

Copy and adapt these sections into the project's `AGENTS.md` and
`QUESTIONS.md`. Read `references/record.md` for placement and Rules column
policy.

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
- Built with: `package.json`, versions pinned there. A job a tool on it does is not written by hand. Chosen, not installed yet: <job>: <tool>
- Check: `npm run check` (CI runs the same command); while writing: `npm run check:quick`
- Run locally: `npm run dev`, needs `.env` from `.env.example`
- Review run: `changed-ui` *(optional: `off` | `changed-ui` | `always`; `review` step 6)*

## Rules

What the check does not catch. It prints the rest.

| Rule | Why | Checked by |
|---|---|---|
| A new order status needs the owner's decision first | ADR 2026-12-01-order-status | review |
| A list says why it is empty | users took a filter for lost data | review |
| `unit-shape`: a feature has only the folders catalog has | ADR 2026-12-01-feature-shape | not yet: no one has broken it; look again 2027-03 |
```

## `QUESTIONS.md`

```markdown
# Questions

Covered: `<part>` (common, <pack>), <YYYY-MM-DD>

- **<Question>** Blocks <the work that would settle it by being built>.
  <Option, its cost>; <option, its cost>. Recommended: <which, why>.
  Meanwhile: <what was done, `proposed`, or nothing>.

## Later

- Before <what makes them due>: <topic>, <topic>
```

## Guidance

```text
Start a session: read QUESTIONS.md, any file in docs/specs/ not marked built,
and the newest in docs/audit/.
A decision the record does not make: picture it shipped and in use for a month,
then found wrong. If one later commit of the same size could not put everything
right, or you cannot tell, stop and ask through the govern skill. Otherwise take
the narrowest choice, comment it, and list it in the report.
Before editing a unit, read the Rules above. Before changing a decision,
read its ADR (file names in docs/adr/ say what was decided).
Write that something is agreed only when you can quote the owner's answer to
that question. What you chose is `proposed`, and its question stays in
QUESTIONS.md. Work that a question there blocks begins by asking it.
Each fact has one home: code and tests say what the app does, a check or a row
what nobody may do, an ADR why. Link to it; do not write it again.
A decision that changed, even in part, gets a new ADR that reads whole; the old
file is deleted and every mention repointed in the same commit. Never a note on
the old one. The govern skill does this.
Never loosen a check, a lint config or a rule to get green.
```

## Flows

The steps live in the skills: each one's description says what it is for, and
its end names what comes next. Copied here they go stale one project at a time.
Write this block, and under it only what this project does its own way; nothing
of its own → leave that part out.

```text
Work goes through keel's skills. Before any change, open the one that fits the
request; when it ends, open the next one it names, without being asked. Stop
only where a skill needs the owner's answer.
Keep the steps still owed in your task list, a skipped one with its reason. A
new message does not cancel them: asked to commit or open a PR, do the review
first if it is owed. After any change to behaviour it is owed, unless the last
step of build-unit says this one needs none.
Here:
- <where specs and tickets live, and what closes them>
- <what the check is, what review reads, where finished work lands>
```
