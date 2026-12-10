# <Feature> — spec

Status: draft | accepted
Date: <YYYY-MM-DD>
Decision: <docs/adr/NNNN-*.md, or "none: the request decides it">
Owner: <who accepted the decision>

## Problem

What is wrong or missing today, and for whom. Two or three sentences.

## Solution

The shape of the answer, in the owner's words. No implementation detail.

## User-visible behaviour

- A customer can …
- The system refuses … with …
- Nothing else about … changes.

## Rules and ADRs to keep

| Rule id | What it means here |
|---|---|
| `error-body` | failures use the shared error shape |
| `time-source` | the clock is injected, never read directly |

ADR: `docs/adr/0007-....md`

A ticket with no rule names `none` and says why.

## Seams

Chosen seam: `<route handler | use case | command entry point>`.
Existing test that enters through it: `<path or test name>`.

Why this seam, and what a lower one would lock in:

## Out of scope

- …
- …

## Acceptance criteria

- [ ] `<command or test>` passes and covers `<behaviour>`.
- [ ] …
- [ ] The behaviour above is observable without reading internals.

## Assumptions

- … (unconfirmed; the owner should correct this before T1 if wrong)

## Tickets

| Id | Behaviour | Rules | Acceptance | Blocked by |
|---|---|---|---|---|
| T1 | … | `error-body` | AC 1 | none |
| T2 | … | `time-source` | AC 2 | T1 |

First startable ticket: **T1**.
