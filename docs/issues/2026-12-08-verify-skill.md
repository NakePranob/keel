Labels: build
Status: done

# `verify` — หลักฐานว่าของทำงานจริง

**What to build:** `skills/verify/SKILL.md` + template ของ verification skill ประจำโปรเจกต์: launch → doctor → drive → evidence → cleanup + feature map

**Blocked by:** docs/issues/2026-12-08-spec-skill.md

**Done when:**
- [x] บนแอปที่รันได้ ให้ artifact ที่คนอื่นเปิดดูได้ (log, exit code, ภาพ) ไม่ใช่คำอธิบาย
- [x] แอปเริ่มไม่ได้ต้องฟ้องและบอกว่าอะไรขาด ไม่ใช่ผ่านเงียบ
- [x] cleanup คืนสภาพเครื่องหลังรัน
- [x] eval เคส "พิสูจน์ว่าฟีเจอร์นี้ทำงาน" ไปที่ verify ไม่ใช่ prove

## Result

Done 2026-12-08. `skills/verify/SKILL.md` + the project verification-skill template. The pilot drove 5/5 acceptance criteria through a route seam and saved `run.log` + `evidence.md`; app-cannot-start still fails loudly. Trigger matrix 13/14.
