# <Feature>

Status: proposed | accepted
Date: <YYYY-MM-DD>
Owner: <who accepted it>
Glossary: <terms added or changed in GLOSSARY.md, or none>
ADR: <docs/adr/NNNN-*.md for a lasting business rule, or none>

## Problem

What is wrong or missing today, and for whom. Two or three sentences.

## Who

| Actor | May | May not |
|---|---|---|
| customer | cancel own booking | cancel another customer's booking |

## Stories

1. A <actor> can <do something> so that <reason>.
2. …

## Rules

| Rule | Worked example (confirmed) |
|---|---|
| Cancel up to 2 h before start | booking 14:00, cancel 11:59 → refunded; 12:01 → refused |

## Refusals

| When | The user is told | What stays as it was |
|---|---|---|
| too late to cancel | `CANCEL_TOO_LATE` | booking and payment unchanged |

## Edge cases

- <the case> → <what happens> (example)

## Out of scope

- …

## Interview

Q1. <question> — <answer, who answered, date>

<!-- spec continues here -->
