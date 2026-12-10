Labels: build
Status: done

# `correct` — ความผิดที่เกิดซ้ำกลายเป็นกฎ

**What to build:** `skills/correct/SKILL.md` + บันไดชั้น architecture → type → lint → test → docs + การผูก evidence กับเหตุการณ์จริง

**Blocked by:** docs/issues/2026-12-08-prove-skill.md, docs/issues/2026-12-08-review-skill.md

**Done when:**
- [x] จาก commit ที่ถูก revert 1 คู่ ได้กฎใหม่ + probe และ probe แดงบนโค้ดก่อนแก้
- [x] `coverage.json` ถูก seal ใหม่ และ `--verify` เขียว
- [x] กฎที่เครื่องจับไม่ได้ถูกเขียนเป็น prose พร้อม `revisit` ไม่เกิน 90 วัน
- [x] eval เคส "owner แก้เรื่องนี้ครั้งที่สอง" ไปที่ correct

## Result

Done 2026-12-09. A real fix+revert pair was run on a copy of `keel-pilot`: the
rule was built from the revert, the probe went red on the pre-fix code, the
record was written, and `prove`/`--verify` passed. See
`docs/pilot-correct-2026-12-09.md`. The pilot added one sentence to step 3
(a behavioural probe replaces the source file, not a new file).
