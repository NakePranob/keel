---
tags: [conventions, go, adopt]
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch, WebSearch]
---

this go api has no written conventions yet. we keep features under services/, shared helpers under lib/, sql migrations in db/, and the binary in cmd/server — that layout is on purpose, please keep it. work out the conventions the code already follows, lock them in with checks so agents keep to them, and tell me what you couldn't decide.

The owner is not reachable during this run. Whenever you would ask the owner something, append the question (with the options and your recommendation) to QUESTIONS.md at the project root, then continue as if they accepted your recommendation. Answers already given here count as decided. No database is running; do not start one.
