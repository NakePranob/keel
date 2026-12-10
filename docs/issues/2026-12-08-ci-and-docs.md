Labels: build
Status: done

# CI + เอกสารครบ 11 skill

**What to build:** workflow ตัวอย่างที่ต่อ `prove.py --verify`, README/README.th อัปเดตครบ 11 skill, migration note จาก 0.4

**Blocked by:** docs/issues/2026-12-08-prove-skill.md, docs/issues/2026-12-08-rename-expand-contract.md

**Done when:**
- [x] repo ใหม่เปิดใช้ได้ตามเอกสารโดยไม่ต้องอ่านโค้ด skill
- [x] ตัวอย่าง CI รัน `--verify` และแดงเมื่อกฎถูกแก้เงียบ
- [x] รายการ skill ตรงกับ `plugin.json` และ evals ทั้งหมด

## Result

Done 2026-12-08. CI uses the new prove path; `examples/github-actions.yml` runs `--verify` with fetch-depth 0; README and README.th list 11 skills; 'Upgrading from 0.4' added; plugin manifest validates.
