Labels: build
Status: done

# `brief` — หน้าเดียวสำหรับ session ถัดไป

**What to build:** `skills/brief/SKILL.md` — รวมจุดที่ยังเปิด, exception ใกล้หมดอายุ, audit ล่าสุด, ticket ค้าง, unit ที่เพิ่งเปลี่ยน

**Blocked by:** docs/issues/2026-12-08-prove-skill.md, docs/issues/2026-12-08-spec-skill.md, docs/issues/2026-12-08-review-skill.md, docs/issues/2026-12-08-verify-skill.md

**Done when:**
- [x] ทุกบรรทัดชี้ไปที่ไฟล์หรือ rule id ไม่มีข้อสรุปแบบ prose ลอย ๆ
- [x] ใช้เวลาไม่เกินหนึ่งนาทีบน repo ขนาดกลาง
- [x] agent ที่ไม่เคยเห็น repo อ่านแล้วทำงานต่อได้โดยไม่ต้องถามซ้ำ

## Result

Done 2026-12-08. `skills/brief/SKILL.md`, one page with every line pointing at a file/rule id. Trigger matrix 14/14; not yet run on a repo with many open tickets.
