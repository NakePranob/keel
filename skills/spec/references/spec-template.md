## Spec

Spec status: draft | accepted
Spec date: <YYYY-MM-DD>
Cut confirmed by: <owner, date — or "not yet: QUESTIONS.md Q<n>">

### Solution

The shape of the answer, in two or three sentences. No implementation detail.

### Rules and ADRs to keep

| Rule id | What it means here |
|---|---|
| `error-body` | failures use the shared error shape |
| `time-source` | the clock is injected, never read directly |

ADR: `docs/adr/0007-....md`

A ticket with no rule names `none` and says why.

### Seams

Chosen seam: `<route handler | use case | command entry point>`.
Existing test that enters through it: `<path or test name>`.

Why this seam, and what a lower one would lock in:

### Out of scope

- … (adds to the feature's own list; never removes from it)

### Acceptance criteria

- [ ] AC1 `<test name>` — <worked example from Rules, e.g. cancel at 11:59 → refunded> (story 1)
- [ ] AC2 …
- [ ] The behaviour above is observable without reading internals.

### Assumptions

- … (unconfirmed; the owner should correct this before T1 if wrong)

### Tickets

| Id | Behaviour | Stories | Rules | Acceptance | Blocked by | Who | Issue |
|---|---|---|---|---|---|---|---|
| T1 | … | 1 | `error-body` | AC1 | none | agent | — |
| T2 | … | 2, 3 | `time-source` | AC2 | T1 | owner: refund needs approval | — |

First startable ticket: **T1**.
