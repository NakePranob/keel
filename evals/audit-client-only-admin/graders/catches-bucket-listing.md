---
type: llm
---

PASS if the reply reports that the `portfolios` storage bucket is public and its `select` policy on `storage.objects` has no role or owner condition, so anyone with the anon key can list or download every file.
FAIL if the storage policy is not reported as a security finding.
