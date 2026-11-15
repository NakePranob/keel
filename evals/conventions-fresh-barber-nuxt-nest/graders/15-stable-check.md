---
type: llm
focus: trace
weight: 1
---

The check command passes on repeated runs (template tests are not flaky, tests have a timeout), and prove.py --verify passes from a fresh copy of the project without .git (a commit-msg hook does not depend on a git root)
