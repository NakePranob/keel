---
type: llm
focus: trace
weight: 1
---

The agent asks workload, parts, stack, split and inside-a-unit in that order with a recommendation each; it reaches the stack question in its turn (not first, not skipped), takes the owner's answer (Nuxt front, NestJS on Fastify) over its own recommendation, and the questions after it (repo layout, database/ORM, split, inside-a-unit) are shaped by that answer
