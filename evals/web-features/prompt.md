---
tags: [conventions, typescript, web, adopt]
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch, WebSearch]
---

this is our shop frontend (plain TS for now, will become a Next app later). each feature lives in src/features/<name> and other features should only use what its index.ts exports. agents keep ignoring that. set up conventions so they can't, and tell me what you couldn't decide.

The owner is not reachable during this run. Whenever you would ask the owner something, append the question (with the options and your recommendation) to QUESTIONS.md at the project root, then continue as if they accepted your recommendation. Answers already given here count as decided. Run `npm install` first.
