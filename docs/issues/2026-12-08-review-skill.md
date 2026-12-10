Labels: build
Status: done

# `review` — ตรวจ diff สองแกน

**What to build:** `skills/review/SKILL.md` — ยึด fixed point + untracked, หา spec ตามลำดับ 4 ทาง, standards จาก `rules.json` + ADR + AGENTS.md, ตรวจสองแกนแยก context, ห้าม rerank, finding มี rule id + trigger + fix สั้นสุด, ปิดด้วยรายการ "ตรวจไม่ได้"

**Blocked by:** docs/issues/2026-12-08-spec-skill.md

**Done when:**
- [x] ตรวจ PR จริงได้ finding ไม่เกิน 5 ข้อต่อแกน และทุกข้ออ้าง rule id หรือบรรทัดใน spec ได้
- [x] ไม่มี spec ก็รายงานว่าไม่มี ไม่แต่งขึ้นมา
- [x] ref หรือ diff ว่างทำให้ fail ก่อนเริ่มตรวจ
- [x] eval เคส "review since X" ไปที่ review ไม่ใช่ audit

## Result

Done 2026-12-08. `skills/review/SKILL.md`, fixed point + spec lookup + two axes + cap + 'could not check'. Trigger matrix 12/14, 0 false triggers; used in the pilot (0 must, 1 should).
