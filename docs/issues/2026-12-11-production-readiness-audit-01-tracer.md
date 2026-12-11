Labels: build, ready-for-agent
Status: done
Spec: docs/issues/2026-12-11-production-readiness-audit.md
Blocked by: None (can start immediately)

# 01: รอบ readiness ทำงานครบเส้น: secret และ dependency

**What to build:** เจ้าของถาม "พร้อมขึ้น production ไหม" แล้วงานไปที่ audit ไม่ใช่ review; audit เปิด reference ใหม่ ตรวจ secret (tree และ history) กับ dependency ด้วยเครื่องมือของ stack แล้วรายงานส่วน "Ready for production" ที่ทุกหัวข้อมีสถานะ ผ่าน / มี finding / ไม่ได้ตรวจ / not applicable

- [x] คำขอ readiness ไป audit, review ไม่ trigger (trigger eval)
- [x] secret ใน history ถูกรายงานเป็น security finding และค่าของมันไม่อยู่ในรายงานที่ commit
- [x] เครื่องมือที่ไม่มีอยู่ในรายการติดตั้ง ไม่ถูกติดตั้งเอง
- [x] eval case ที่ฝัง key ใน history

## Result

Done 2026-12-11. `skills/audit/references/readiness.md` with the step in audit; evals `evals/audit-readiness*` all pass with keel (offline Δ +0.50 and small Δ +1.00 over no keel; the planted-problems case passes without keel too, so it guards against regressions only); trigger cases audit 3/3 new, review stays quiet on both.
