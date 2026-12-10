Labels: build
Status: done

# Prefactor: rule addressing + incident evidence

**What to build:** ทุกกฎมี id ที่ `review` อ้างได้ตรง และ `rules.json` รับ evidence ชนิด `incident` (commit / revert + วันที่) ถ้า field มีอยู่แล้ว ให้ปิดใบนี้ด้วยการยืนยันผล ไม่ต้องแก้โค้ด

**Blocked by:** None (can start immediately)

**Done when:**
- [x] ทุก rule ที่ enforced มี id ไม่ซ้ำ และอ้างในรูปแบบเดียวจาก skill อื่นได้
- [x] `rules.json` validate ผ่านกับ `evidence.kind = incident` ที่อ้าง commit จริง
- [x] `prove.py` และ `test_prove.py` ผ่านกับ evidence ใหม่
- [x] ไม่มี SKILL.md ใดเปลี่ยนพฤติกรรมจากใบนี้

## Result

Done 2026-12-08. `prove.py` rejects duplicate and non-kebab rule ids; `evidence.kind = incident` is covered by `test_prove.py`, which exits 0.
