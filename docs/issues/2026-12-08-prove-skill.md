Labels: build
Status: done

# แยก `prove` ออกจาก conventions

**What to build:** `skills/prove/SKILL.md` + script ที่เรียกได้เดี่ยว; `conventions` ส่งงาน step 5–6 มาที่นี่แทนการทำงานเอง; เอกสารวิธีต่อ `prove.py --verify` เข้า CI

**Blocked by:** docs/issues/2026-12-08-prefactor-rule-addressing.md

**Done when:**
- [x] เรียก prove เดี่ยวบน repo ที่มี `.conventions/` ได้ และรายงาน rule → probe → error ที่เห็นจริง
- [x] แก้ `coverage.json` ด้วยมือแล้ว `--verify` แดง (เดโมได้)
- [x] probe ที่ไม่ถูกจับทำให้ check ถูกแก้ ไม่ใช่ probe ถูกลดความแรง
- [x] `conventions` ยังผ่าน eval เดิมหลังย้ายงาน

## Result

Done 2026-12-08. `skills/prove/SKILL.md`; `prove.py`/`test_prove.py` moved to `skills/prove/scripts/`; conventions step 6 hands off instead of proving. `test_prove.py` exits 0, including the coverage tamper case.
