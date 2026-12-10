Labels: build
Status: declined

# Rename แบบ expand–contract

**What to build:** shape / new-unit / edit-unit / reshape พร้อม "formerly X" ใน description, cross-ref, README สองภาษา, evals

**Blocked by:** docs/issues/2026-12-08-eval-matrix.md

**Done when:**
- [ ] release แรกยังเรียกชื่อเดิมได้ทั้งสองทาง
- [ ] release ที่สองลบชื่อเดิมหลัง eval แสดงว่า route ดีขึ้นหรือเท่าเดิม
- [ ] ไม่มีลิงก์เสียใน README, plugin.json, evals

## Result

Declined for 1.0 on 2026-12-08. The matrix shows `change-unit` 16/16, `add-unit` 16/17, `conventions` 13/14, `refactor` 12/13 with 0 false triggers: the names already route, so a rename is cost without a measured gain. No name was removed; revisit after behavioural evals.
