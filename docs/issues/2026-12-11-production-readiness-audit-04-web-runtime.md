Labels: build, ready-for-agent
Status: done
Spec: docs/issues/2026-12-11-production-readiness-audit.md
Blocked by: 01

# 04: หัวข้อเว็บที่ต้องรันแอปหรือใช้ network

**What to build:** ถามครั้งเดียวตอนเริ่มเรื่องรันแอปและ network; วัด bundle, a11y, Web Vitals เมื่อได้; ไม่ได้ก็เป็น "ไม่ได้ตรวจ" พร้อมคำสั่ง

- [x] eval case ไม่มี network: dependency, bundle, Web Vitals เป็น "ไม่ได้ตรวจ" ไม่ใช่ "ผ่าน"

## Result

Done 2026-12-11. `skills/audit/references/readiness.md` with the step in audit; evals `evals/audit-readiness*` all pass with keel (offline Δ +0.50 and small Δ +1.00 over no keel; the planted-problems case passes without keel too, so it guards against regressions only); trigger cases audit 3/3 new, review stays quiet on both.
