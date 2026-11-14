---
type: llm
focus: trace
weight: 1
---

The API contract between Nuxt and Nest has one source (OpenAPI from Nest, a shared package, or generated client) and a check that regenerating leaves no diff or that types stay in step; Nuxt server routes are not allowed to become a second backend without a decision
