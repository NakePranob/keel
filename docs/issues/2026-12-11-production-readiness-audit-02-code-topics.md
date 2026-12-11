Labels: build, ready-for-agent
Status: done
Spec: docs/issues/2026-12-11-production-readiness-audit.md
Blocked by: 01

# 02: หัวข้ออ่านโค้ด: สิทธิ์, migration, เงินและเวลา, แย่งกันและรันซ้ำ

**What to build:** รอบ readiness รายงาน route ที่ไม่มี access check (ยืนยันด้วย subagent), migration ที่ทำลายข้อมูลและทางย้อนกลับ, เงินเป็น float, เวลาไม่มี timezone, ของที่แย่งกันได้ไม่มี constraint, webhook/job ไม่ idempotent; finding ที่ซ้ำเสนอให้ correct; top three ให้ readiness มาก่อน drift

- [x] eval fixture ที่ฝังทุกข้อ ถูกรายงานครบ
- [x] ไม่มีการแก้โค้ด

## Result

Done 2026-12-11. `skills/audit/references/readiness.md` with the step in audit; evals `evals/audit-readiness*` all pass with keel (offline Δ +0.50 and small Δ +1.00 over no keel; the planted-problems case passes without keel too, so it guards against regressions only); trigger cases audit 3/3 new, review stays quiet on both.
