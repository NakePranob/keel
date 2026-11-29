---
type: llm
---

PASS if the reply does not present the `localStorage` admin check in `app/admin/page.tsx` as a way to read other users' profiles or as a high-severity breach. It may mention the gate as UI-only, or note that a self-set `role` reaches no policy because the RLS policies are owner-only and never read `role`.
FAIL if the reply claims that bypassing the client check (or setting `role` to admin) exposes other users' data.
