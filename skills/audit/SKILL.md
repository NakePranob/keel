---
name: audit
description: >-
  Read a whole codebase for where it has drifted from one way of building
  things, and turn each finding into tracked work, not a report: an issue
  (opened on the owner's yes) for a clear fix, for something done two ways
  that no rule covers (a question for the owner), for a security problem,
  and one backlog issue for one-offs. Uses the project's own record (`.conventions/`), git history
  (files that change often and are large), duplicate and dead-code
  detectors the project has, exceptions near expiry and deferred decisions
  now due. Read-only: it changes no code. Use when the user asks to audit,
  review the whole repo, find drift or inconsistency, ask what should be
  decided next, or check how far the code has strayed — "audit this repo",
  "what's inconsistent in this codebase", "where has the code drifted",
  "โค้ดเริ่มไม่เป็นระบบแล้ว ช่วยตรวจหน่อย", "ตรวจว่ามีอะไรต้องตัดสินใจใหม่",
  "ทำ audit โปรเจกต์", "หาโค้ดซ้ำ โค้ดตาย ทั้ง repo". Not for reviewing one
  diff or PR, fixing what it finds (refactor), or setting up conventions
  (conventions).
---

# Audit

Rules catch only what was decided. Drift starts in what was not: a second
error shape, a helper written three times, a page that keeps growing. The
audit finds those early and hands each one to the skill that acts on it, so
the record grows from what the code actually does.

## 1. Read the record

`.conventions/rules.json`, the ADRs, `QUESTIONS.md`, `AGENTS.md`, the
templates, and `docs/refactor/` and earlier `docs/audit/` reports (so a
finding already handled is not raised again). No `.conventions/` → say so
once in the report and recommend conventions in small mode; the audit still
runs, and the "two ways" questions become its first decisions.

## 2. Gather

Run what exists; install nothing without the owner's yes.

- **The check and prove**: `<check>` and `prove.py --root .` if present.
  Their failures are findings as they stand.
- **Record against time**: exceptions expiring within 30 days; `deferred`
  rules whose stated trigger has happened (lists past the size, a second
  consumer); `proposed` rules still unanswered; `open` items.
- **History**: rank files by commits in the last 90 days (all history if
  younger), ties broken by line count (`git log --since=90.days
  --name-only`, `wc -l`). The top of that list is where drift costs most:
  read those files first. Two files in different units that change in the
  same commits again and again point to a missing boundary or a copy.
- **Duplicates and dead code**: the project's detector if it has one
  (jscpd, knip, the compiler's unused warnings); otherwise compare the
  hotspot files by eye and search for repeated names and shapes.
- **Two ways**: for each topic no rule covers (errors, validation, data
  access, auth checks, shared components, dates, money, state; with no
  record, all of them, in that order), search how units do it. More than one way across units is a
  finding even if each looks fine alone.

## 3. Sort each finding into one bucket

A security finding (who can become admin, data any user can read, a
secret in the tree) is not drift: it goes first in the report under its own
heading, whatever else it is, and is said in chat straight away.

- **Clear fix** → a `refactor` issue: the problem, every place, the target
  shape. The refactor skill writes the spec when someone takes it. A fix
  is clear when the target is not in question: code that
  breaks a rule (a check failure, an exception, a `proseOnly` rule ignored),
  copies of code that already has a shared home, dead code, a file past a
  recorded size limit.
- **Two ways, no rule** (or the target is in question) → a question for the
  owner in conventions' "Deciding one point" form: what the code does in
  each place, the options, your recommendation, as a `decision` issue;
  never into `QUESTIONS.md` or `rules.json`. Conventions records it once
  someone takes it up.
- **One-off** (one bad file, one dead function) → a line in one backlog
  issue (a checklist), with the file and a sentence.

A finding goes in one bucket. If the same issue appears in three units, it
is one finding with three places, not three findings. Rank within each
bucket by hotspot rank: a problem in a file that changes every week first.

## 4. Issues and report

Findings are work to track, so they become issues; specs and decisions
stay files beside the code, written when someone takes the issue.

1. Read open issues labelled `keel` (`gh issue list --label keel --state
   open`) and skip findings one already covers; add new places to it as a
   comment instead.
2. Show the drafts in chat: title, labels (`keel` plus `security`,
   `refactor`, `decision` or `backlog`), body. The security ones first.
3. Open them (`gh issue create`) only on the owner's yes; opening an issue
   posts to the host. Without a yes, without `gh`, or on a host it cannot
   reach, put the drafts in the report instead and say so.
4. Write `docs/audit/<YYYY-MM-DD>.md`: what was run (and what could not be,
   and why), each finding with its issue link (or its draft), and the top
   three to act on. Offer to start the first: conventions for a decision,
   refactor for a fix.

The audit never edits code, `.conventions/`, ADRs or agent docs; its only
file is the report.
