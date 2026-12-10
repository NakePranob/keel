Labels: build
Status: done

# Grilling reference + เขียน conventions step 3 ใหม่

**What to build:** `conventions/references/grilling.md` — design tree, frontier ต่อรอบ, ทุกคำถามมีคำตอบแนะนำ, หา fact เอง; แล้วให้ step 3 ของ `conventions` ใช้ไฟล์นี้แทนการถามทีละข้อแบบเดิม (โหมด small ยังเหมือนเดิม)

**Blocked by:** None (can start immediately)

**Done when:**
- [x] session บน repo ที่ยังไม่มี `.conventions/` ถามเป็นรอบ มีเลขข้อและคำแนะนำทุกข้อ
- [x] คำตอบลง `interview.md` และ `rules.json` พร้อม rule id ทันที ไม่ค้างในแชท
- [x] ไม่มีคำถามที่อ่านโค้ดหรือรันคำสั่งตอบได้ (มี eval เคสคุม)
- [x] `conventions` ยังทำงานโหมด small ได้โดยไม่ถามเกินชุดเดิม

## Result

Done 2026-12-08. `conventions/references/grilling.md` (design tree, frontier rounds, recommendation-first, find facts yourself) and step 3 now uses it; small mode unchanged. Trigger matrix: `conventions` 13/14, 0 false triggers.
