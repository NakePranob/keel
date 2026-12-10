Labels: build
Status: done

# Eval harness + ตาราง trigger

**What to build:** eval ต่อ skill + เคสที่ชนกันโดยตรง: new vs edit unit, audit vs review, prove vs verify, spec vs conventions

**Blocked by:** docs/issues/2026-12-08-correct-skill.md, docs/issues/2026-12-08-brief-skill.md

**Done when:**
- [x] รันเมทริกซ์ทั้งหมดได้ด้วยคำสั่งเดียว และรายงานผลเป็นตาราง
- [x] คู่ที่สับสนบ่อยมีเคสครบทั้งสองทิศ
- [x] ผลพอใช้ตัดสิน rename ได้ (มีตัวเลข ไม่ใช่ความเห็น)

## Result

Done 2026-12-08. `tools/trigger_matrix.py` runs all skills in one command and prints rate / false triggers / misses. Results: `docs/eval-matrix-2026-12-08.md`; 11 skills, 0 false triggers, 9/11 at or above 90%.
