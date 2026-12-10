Labels: build
Status: done

# Pilot วงจรเต็มบน repo จริง

**What to build:** รัน shape → spec → new-unit → verify → review → correct บน repo จริง 1 ตัว แล้วเขียนรายงาน

**Blocked by:** docs/issues/2026-12-08-prove-skill.md, docs/issues/2026-12-08-spec-skill.md, docs/issues/2026-12-08-review-skill.md, docs/issues/2026-12-08-correct-skill.md, docs/issues/2026-12-08-verify-skill.md, docs/issues/2026-12-08-brief-skill.md

**Done when:**
- [x] วงจรจบโดยไม่ต้องแก้ SKILL.md มือกลางทาง (ถ้าต้องแก้ ให้เปิด issue ใหม่)
- [x] รายงานมีตัวเลข: คำถามที่ถาม, finding ต่อแกน, ครั้งที่ต้องแก้ซ้ำ
- [x] ระบุชัดว่าอะไรคือข้อจำกัดของ pilot นี้

## Result

Done 2026-12-09. spec → change-unit → verify → review ran in `docs/pilot-1.0.md`;
`correct` ran on a real fix+revert in `docs/pilot-correct-2026-12-09.md`;
`audit` → `brief` ran in `docs/pilot-full-loop-2026-12-09.md`. One SKILL.md edit
was needed (`correct` step 3) and is recorded as
`docs/issues/2026-12-09-correct-probe-replaces-source.md`, per the rule.
