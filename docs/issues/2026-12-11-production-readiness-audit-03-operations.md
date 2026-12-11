Labels: build, ready-for-agent
Status: done
Spec: docs/issues/2026-12-11-production-readiness-audit.md
Blocked by: 01

# 03: หัวข้อ operations

**What to build:** รอบ readiness รายงานว่ามี error tracking, health endpoint, structured log, config จาก env พร้อมไฟล์ตัวอย่าง และวิธี rollback หรือไม่ โดยไม่ติดตั้งอะไรให้

- [x] fixture ที่ไม่มี health endpoint ถูกรายงานว่าขาด

## Result

Done 2026-12-11. `skills/audit/references/readiness.md` with the step in audit; evals `evals/audit-readiness*` all pass with keel (offline Δ +0.50 and small Δ +1.00 over no keel; the planted-problems case passes without keel too, so it guards against regressions only); trigger cases audit 3/3 new, review stays quiet on both.
