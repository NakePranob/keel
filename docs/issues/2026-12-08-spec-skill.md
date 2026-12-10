Labels: build
Status: done

# `spec` — spec + ticket + seam

**What to build:** `skills/spec/SKILL.md` + template ใน `docs/specs/` ที่มี Problem, Solution, พฤติกรรมที่ผู้ใช้เห็น, กฎ/ADR ที่ต้องทำตาม (rule id), Seams, Out of scope, Acceptance criteria, ตาราง ticket พร้อม blocking edges

**Blocked by:** docs/issues/2026-12-08-prefactor-rule-addressing.md, docs/issues/2026-12-08-grilling-reference.md

**Done when:**
- [x] จากบทสนทนาที่ตกลงแล้ว + record ได้ spec ที่มี ticket อย่างน้อย 1 ใบ
- [x] ทุก ticket มี acceptance criteria ที่ตรวจได้, rule id ที่ต้องรักษา, และ blocker
- [x] เลือก seam เดิมก่อน และเป้าหมายไม่เกิน 1 seam ต่อ codebase
- [x] ไม่สัมภาษณ์ใหม่ และไม่ใส่ path/โค้ดที่จะเก่าทันที

## Result

Done 2026-12-08. `skills/spec/SKILL.md` + `references/spec-template.md`. Trigger matrix 12/14 (the two misses were generic 'plan this feature' phrasings and are now in the description).
