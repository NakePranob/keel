<p align="center">
  <img src="assets/banner.svg" alt="keel: coding agent สร้างทุก feature ตามที่โปรเจกต์ตัดสินไว้" width="100%">
</p>

[English](README.md) · ภาษาไทย

coding agent ของคุณจะสร้างทุก feature ตามที่โปรเจกต์ตัดสินไว้ ไม่ใช่ตามโค้ดที่มันบังเอิญเห็นล่าสุด

<p align="center">
  <img src="assets/agent-demo.gif" alt="สามขั้น: keel ถามว่าลบ order ได้ไหมแล้วบันทึกเป็น ADR 0003; เมื่อสั่งให้ลูกค้ายกเลิก order ได้ agent เขียน cancelOrder เป็นการเปลี่ยนสถานะที่ปฏิเสธ order ที่ส่งแล้ว และ check ผ่าน; prove.py แสดงว่าแต่ละกฎจับได้ ยังเปิดอยู่ หรือเป็นแค่ข้อความ" width="100%">
  <br><sub>โค้ด ผล check และผล prove มาจากการรันจริงบนร้านค้าตัวอย่าง</sub>
</p>

> **เวอร์ชัน 2.0** ทดสอบโดยผู้พัฒนาเองกับโปรเจกต์ TypeScript
> ไม่กี่ตัว, Go หนึ่งตัว และ Python หนึ่งตัว อาจยังมีช่องโหว่ ยินดีรับรายงานจาก stack อื่น

## คุ้นๆ ไหม

- สั่งให้ทำ feature ใหม่ แล้ว agent เขียนไม่เหมือน feature ก่อนหน้า ทั้งโครงโฟลเดอร์
  รูปแบบ error และวิธีคุยกับฐานข้อมูล
- มัน import ไส้ในของ module อื่น เพราะไม่มีอะไรบอกว่าห้าม
- helper ตัวเดียวกันถูกเขียนซ้ำสามที่
- "ยกเลิก order" ลบแถวทิ้ง ทั้งที่ทีมตกลงกันว่าจะเก็บประวัติไว้
- กฎมีอยู่แค่ในหัว หรือในเอกสารที่ agent อ่านผ่านๆ
- มี lint rule อยู่ แต่ไม่เคยมีใครเห็นมัน fail สักครั้ง

## ทำงานยังไง

keel เรียก feature ว่า *unit* คือสิ่งที่โปรเจกต์ทำซ้ำๆ เช่น API module, route ของเว็บ,
หน้าจอแอปมือถือ หรือ background job

1. **ตกลงแกนเล็กๆ ก่อน** unit คืออะไร อยู่ที่ไหน ใครเรียกใครได้ template หนึ่งตัว
   และคำสั่ง check หนึ่งคำสั่ง ทุกการตัดสินใจถูกบันทึกไว้ใน repo และมี check ใน CI
   คุมเมื่อมีความผิดจริงหรือคุณตัดสินให้คุม (setup แบบ quick เขียนกฎก่อน แล้วสร้าง
   check ครั้งแรกที่มีคนทำผิดกฎนั้น)
2. **สร้างตามแกนนั้น** unit ใหม่ก๊อปจาก template การแก้ไขทำตามแบบที่ unit นั้น
   ทำอยู่แล้ว ใครทำผิดกฎ CI จะ fail
3. **เรื่องที่เหลือตัดสินเมื่อถึงเวลา** ครั้งแรกที่ unit ต้องใช้เรื่องที่ยังไม่มีใครตัดสิน
   (การลบข้อมูล เงิน รูปแบบ error ใหม่) agent จะถามคุณแทนการเดา แล้วคำตอบกลายเป็น
   กฎพร้อม check
4. **จับจุดที่เริ่มเพี้ยน** audit หาจุดที่โค้ดเริ่มทำเรื่องเดียวกันสองแบบ แล้วเปลี่ยน
   แต่ละเรื่องเป็น issue ให้แก้หรือให้ตัดสิน ก่อน launch ถามว่า "พร้อมขึ้น production
   ไหม" audit จะตรวจเรื่องที่พลาดแล้วแพงด้วย: secret ใน history, route ที่ไม่เช็คสิทธิ์,
   migration ที่ทำข้อมูลหาย, เงินที่เป็น float, retry ที่ทำซ้ำสองรอบ, dependency ที่มี
   ช่องโหว่ และมี error tracking, health check, rollback หรือยัง ทุกหัวข้อได้สถานะ
   ผ่าน, มี finding หรือไม่ได้ตรวจพร้อมเหตุผล
5. **ตัดสินแต่ละฟีเจอร์ก่อนสร้าง** keel ถามคุณว่าฟีเจอร์ต้องทำอะไร (ใครทำได้ กฎ
   อะไรถูกปฏิเสธ และ edge case พร้อมตัวอย่างที่มีตัวเลข) แล้วเขียนคำตอบไว้ในที่ที่
   spec และ test ใช้ต่อ
6. **ตรวจ พิสูจน์ และเรียนรู้** ฟีเจอร์ที่ตัดสินแล้วกลายเป็น spec และ ticket ที่คุณยืนยัน;
   diff ทุกใบถูกตรวจกับกฎ spec และสิ่งที่มันอาจไปพัง; ฟีเจอร์ที่เสร็จถูกรันจริงบนแอป; และความผิด
   เดิมครั้งที่สองกลายเป็นกฎ ไม่ใช่การแก้ครั้งที่สาม

ทุกฟีเจอร์ผ่าน 3 ตัว และมีแผนคั่นกลางเมื่องานใหญ่:

| Skill | ใช้เมื่อ |
|---|---|
| `grill` | ตัดสินว่าฟีเจอร์ต้องทำอะไร เป็นกฎมีเลข แต่ละข้อมีตัวอย่างที่คุณยืนยัน |
| `spec` | เฉพาะงานที่ยาวหลาย session หรือต้องให้คุณตัดสินกลางทาง แตกเป็นตาราง ticket สั้นๆ ให้คุณยืนยัน |
| `build-unit` | สร้างหรือแก้โดยเขียน test ก่อน หรือแก้บั๊กโดยเริ่มจาก repro ที่ fail |
| `review` | ตรวจ diff กับกฎและไฟล์ฟีเจอร์ แล้วรันฟีเจอร์จริง |

และอีก 5 ตัวที่ใช้เป็นครั้งคราว:

| Skill | ใช้เมื่อ |
|---|---|
| `govern` | ครั้งแรกเพื่อตกลงวิธีสร้างโค้ด (แบบ quick ใช้ไม่กี่นาที) แล้วตัดสินทีละเรื่อง และพิสูจน์ check ซ้ำ |
| `correct` | ความผิดเดิมครั้งที่สอง กลายเป็น check |
| `refactor` | แก้โค้ดที่ผิดกฎ รวมโค้ดซ้ำ แยกส่วนที่ใหญ่เกิน |
| `audit` | หาว่าโค้ดเพี้ยนไปตรงไหน |
| `brief` | สรุปหน้าเดียวสำหรับ session ถัดไป |

ไม่ต้องเรียกชื่อ skill เอง พูดว่า "เพิ่มหน้า settings" agent จะเลือก `build-unit` ให้

**ทางเข้า 2 แบบ** วางแผนก่อน (`govern` ครั้งเดียว แล้วทุกฟีเจอร์ `grill` → `spec` →
`build-unit`) หรือเริ่มจาก
ความเสียหาย: เมื่อเจ้าของต้องแก้เรื่องเดิมครั้งที่สอง `correct` จะสร้างกฎจาก
ความผิดจริง ส่วน `audit` คือการกวาดเป็นรอบระหว่างสองทางนี้

ทุกคำถามที่ keel ถามจะบอกว่าโค้ดตอนนี้ทำอย่างไร ให้ตัวเลือกพร้อมต้นทุน และคำแนะนำ:

```text
Q4. feature คุยกันยังไง?
    ตอนนี้: cart import catalog/products.ts ตรงๆ
    a) ผ่าน index.ts ของแต่ละ feature เท่านั้น ต้นทุน: export หนึ่งครั้งต่อการใช้
    b) อะไรก็ได้ ต้นทุน: ทุก feature ทำ feature อื่นพังได้
    แนะนำ: a) และ import ใน cart ที่มีอยู่จะเป็นจุดแรกที่ต้องแก้
```

## ทุก check ถูกพิสูจน์

check ที่ไม่เคย fail อาจไม่ได้จับอะไรเลย ก่อน keel จะเขียน check ใดๆ มันกำหนด
violation ที่ check ต้องจับได้ไว้ก่อน รวมถึงแบบที่ซ่อนมา แล้วปลูก violation แต่ละตัว
ลงในสำเนาของโปรเจกต์ และรัน check ของคุณกับมัน

ตัวอย่างนี้ CI เขียวอยู่ check ขอบเขตเป็นแค่การเทียบข้อความ และพลาดตัวนี้ไป:

```ts
// src/features/cart/zz_probe2.ts
export { findProduct } from "../catalog/./products.ts";
```

<p align="center">
  <img src="assets/prove-demo.gif" alt="prove.py รัน: feature-public-api fail เพราะ zz_probe2.ts ผ่าน check; หลังแก้ check แล้ว ทุกกฎจับได้" width="100%">
</p>

สิ่งที่ถูกแก้คือ check ไม่ใช่ probe พอ check resolve path จริงแทนการเทียบข้อความ
รอบเดียวกันก็จับได้

กฎจะบังคับใช้ได้ก็ต่อเมื่อคุณรับ ADR ของมันแล้ว และ ADR นั้นบอกว่าอะไรทำให้กฎเกิด:
ความผิดที่เกิดขึ้นจริง หรือสิ่งที่คุณเลือกไว้ตั้งแต่ต้น กฎที่ agent แนะนำเป็น `candidate`:
probe ยังรัน แต่ไม่ถูก seal และไม่บังคับ unit ไหน กฎที่ไม่ใช้หรือรอไว้ก่อนเป็น `off`
พร้อมเหตุผล มีแค่สามสถานะนี้

ใส่ `prove.py --verify` ใน CI ทุก push (เทียบ seal ใช้ไม่กี่วินาที) และ `--verify --full`
ทุกคืน (ฝัง probe ใหม่ทุกตัว รัน check เต็มหนึ่งครั้งต่อ probe) แล้วกฎที่ถูกเพิ่ม ลบ
หรือเลิกจับได้จะโผล่ให้เห็นตอน review:

```yaml
# .github/workflows/ci.yml ในโปรเจกต์ของคุณ
on: { push: { branches: [main] }, pull_request: {} }
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: <make check | npm run check | ./gradlew check>
      - run: python3 .conventions/prove.py --verify --root .
      # รันทุกคืน ไม่ใช่ทุก push: python3 .conventions/prove.py --verify --full --root .
```

`coverage.json` ถูกผูกกับข้อสอบของแต่ละกฎ (ข้อความกฎ, check, enforcer config, probe
และ exception) แก้อย่างใดอย่างหนึ่งจึงเห็นเป็น diff ในรอบเดียวกัน และ `--verify` พิมพ์คำสั่งที่ใช้ seal ใหม่ให้
วันที่ที่เลยกำหนด (revisit, วันหมดอายุของ exception) แค่เตือน ไม่ทำให้ CI แดง สิ่งที่มันกันไม่ได้คือ PR เดียวที่แก้กฎ
probe และ `coverage.json` พร้อมกัน ซึ่งเป็นหน้าที่ของ CODEOWNERS บน `.conventions/`
(รวม template และ manifest ของมัน) และ branch protection มันยัง fail เมื่อเจอ exception ที่หมดอายุ กฎที่ชี้ไปที่โฟลเดอร์
ที่ไม่มีแล้ว และการตัดสินใจที่ accepted แต่ไม่มีใครเซ็น

template ได้การตรวจแบบเดียวกัน prove.py ก๊อปทุก template ไปที่ path `sample`
เปลี่ยนชื่อ placeholder แบบที่ build-unit ทำ แล้วรัน check กับมัน — template ที่เลิกคอมไพล์
หรือยังเก็บชื่อเดิมไว้ใน path จะ fail ใน CI แม้มี unit จริงแล้ว และ template ต้องมี `from`
(unit หรือแหล่งที่มา พร้อมวันที่เทียบครั้งล่าสุด) กับ `<dir>.md` ที่บอกแต่ละโฟลเดอร์เก็บอะไร
และ import อะไรได้ ไม่งั้น `unit-shape` จะทำให้ template ที่ผิดกลายเป็นมาตรฐาน
เพราะมันเทียบ unit กับ template ไม่ใช่กับ decision

## เหมาะกับใคร

**เหมาะ:**
- โปรเจกต์ที่ไม่มี framework กำหนดโครงสร้างให้ (Next.js กับ Supabase, Express,
  Go service, monorepo ที่ออกแบบเอง)
- ทีมที่ให้ agent หรือคนที่เพิ่งเข้ามาเขียนโค้ดเป็นส่วนใหญ่
- codebase ที่เริ่มมีเรื่องเดียวกันทำสองแบบแล้ว

**อาจไม่คุ้ม:**
- prototype ที่จะทิ้ง หรือ script สุดสัปดาห์
- โปรเจกต์ที่ framework ตัดสินเรื่องโครงสร้างและขอบเขตให้แล้ว (Rails, Nx workspace
  ที่ใช้ generator) และทีมก็ทำตาม
- ทีมที่จะไม่ตอบคำถามว่าโค้ดควรสร้างอย่างไร: keel บันทึกการตัดสินใจ ไม่ได้ตัดสินแทนคุณ

## เริ่มใช้งาน

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

แล้วในโปรเจกต์ของคุณ:

```text
you: วาง convention ให้ repo นี้หน่อย
```

**ครั้งแรกจะเจออะไร** agent อ่านโค้ด สรุปโครงสร้างในข้อความเดียวให้คุณยืนยันหรือแก้
ถ้าโปรเจกต์มีโค้ดแล้ว แค่นี้ก็จบ (**quick**) มันเขียน `AGENTS.md` พร้อมลำดับ skill
และจะสร้าง check เมื่อมีคนทำผิดกฎครั้งแรก ถ้าขอแบบ **small** มันจะถามสิ่งที่ unit แรก
ขาดไม่ได้และสร้าง check ทันที ถ้าขอแบบ **full** มันจะถามทุกหัวข้อตั้งแต่ต้น
(error, เงิน, เวลา, auth, testing, Git และอื่นๆ) ประมาณ 20 คำถาม ใช้เวลา 30–50 นาที
ในการรันของเรา โหมด small ยังไม่เคยจับเวลากับเจ้าของจริง ตอนลองกับแอป Next.js +
Supabase ที่มีอยู่แล้ว ได้กฎโครงสร้าง 3 ข้อ และคำถามค้างไว้ 8 ข้อ

**ไฟล์ที่ถูกเขียนลง repo:**

```text
docs/adr/            บันทึกการตัดสินใจสั้นๆ หนึ่งไฟล์ต่อหนึ่งเรื่อง
.conventions/
  rules.json         ทุกกฎ การตัดสินใจเบื้องหลัง และอะไรเป็นตัว check
  templates/         unit ที่ทุกคนก๊อป ถูก build และ test ใน CI
QUESTIONS.md         เรื่องที่ยังรอคำตอบจากคุณ
AGENTS.md            สิ่งที่ agent ทุกตัวต้องอ่านก่อนแตะโค้ด
```

หลังจากนั้นจะมี `docs/refactor/` (spec หนึ่งไฟล์ต่อหนึ่ง refactor อยู่ใน PR ของมัน)
และ `docs/audit/` (สรุปผล audit) ถ้ายังไม่มี `CLAUDE.md` จะเพิ่มไฟล์บรรทัดเดียว
(`@AGENTS.md`) ให้

`rules.json` มี `known-places`, `unit-shape` และ `no-cycles` เสมอ (เพิ่ม
`shared-no-unit-import` เมื่อมีโฟลเดอร์ shared) โปรเจกต์ที่ไม่ต้องการกฎไหน
ตั้งเป็น `off` พร้อมเหตุผล ทุก ADR ที่ accepted มีบรรทัด `Rules:`
บอกว่าตัวเองตัดสินกฎไหน เพื่อไม่ให้ ADR ตัดสินรูปร่างแล้ว `rules.json`
ว่างเปล่าแต่ `--verify` ยังเขียว โปรเจกต์เดิม: เพิ่มกฎเหล่านี้กับบรรทัด
`Rules:` ครั้งเดียว แล้วรัน `prove.py` เพื่อ seal ใหม่

**keel ถามคุณเมื่อไร** ถามทันทีเมื่อเดาผิดแล้วต้องรื้องานทีหลัง: เงิน การลบข้อมูล
สิทธิ์ schema ของฐานข้อมูล และสัญญาที่ภายนอกใช้ เรื่องอื่นรวมไว้ถามครั้งเดียวตอนจบงาน
ถ้าไม่ว่าง agent จะทำต่อตามคำแนะนำของมัน ติดป้าย `proposed` ไว้ทุกข้อ และรวมคำถาม
ไว้ใน `QUESTIONS.md`

**อะไรต้องรอ yes จากคุณเสมอ** การเปลี่ยน CI, Git hook หรือ agent hook, การเปิด
issue บน host ของคุณ และการเขียนโค้ดเดิมใหม่ โค้ดที่ผิดกฎใหม่เก็บไว้เป็น exception
ที่มีวันหมดอายุได้

## ทำไมไม่ใช้แค่ AGENTS.md หรือ lint rule

- **AGENTS.md อย่างเดียว** เป็นแค่ข้อความ agent อาจอ่านผ่านๆ และไม่มีอะไร fail เมื่อ
  โค้ดไม่ทำตาม keel ยังเขียน AGENTS.md ให้ และกฎแต่ละข้อจะมี check ที่พิสูจน์แล้วเมื่อถูกบังคับใช้ ก่อนหน้านั้น record บอกตรงๆ ว่ายังไม่ได้ตรวจ
- **lint rule อย่างเดียว** (eslint-plugin-boundaries, dependency-cruiser, ArchUnit)
  บังคับกฎได้ แต่ต้องมีคนตัดสินกฎ ดูแล config ให้ตรงความจริง และแสดงให้เห็นว่ามัน fail
  ได้จริง keel ช่วยคุณตัดสิน ใช้เครื่องมือนั้นเมื่อเหมาะ และพิสูจน์ว่า check fail ได้
- **template generator** ให้สำเนาแรก keel ทำให้ template ยัง build ผ่านใน CI และ
  agent อ่านการตัดสินใจที่ template แสดงไม่ได้ก่อนแก้ unit
- **AI reviewer ที่ตรวจทุก PR** จับปัญหาหลังเขียนเสร็จ ทุกครั้ง keel ตัดสินครั้งเดียว
  แล้วให้ check ที่ให้ผลแน่นอนคุมไว้

## ใช้คู่กับ skill อื่น

keel ครอบทั้ง flow เอง ตั้งแต่คำถามแรกเรื่องฟีเจอร์จนถึง review diff ไม่ส่งขั้นไหนให้
workflow skill ชุดอื่น skill อื่นใช้เป็นแหล่งความรู้ของ stack เท่านั้น

keel เก็บสิ่งที่โปรเจกต์ของคุณตัดสินใจไว้ ตัวมันเองไม่มีความรู้เรื่อง React, Go หรือ
database ก่อนจะถามว่าโค้ดควรแบ่งยังไง มันจะหาแหล่งความรู้ของ stack คุณก่อน คือ skill
ที่ติดตั้งไว้แล้ว ถ้าไม่มีก็ให้ subagent อ่าน docs ทางการตามเวอร์ชันใน manifest
มันจะเสนอติดตั้ง skill ก็ต่อเมื่อคุณต้องการ บอกว่าทับกับตัวไหน และอ่านให้ก่อน แต่ละ
หัวข้อมีแหล่งเดียว และ `AGENTS.md` เขียนไว้ว่าถ้า skill ขัดกับ `.conventions/` ให้
record ของคุณชนะ คำแนะนำของ skill จะกลายเป็นกฎก็ต่อเมื่อคุณตัดสินใจ แล้วถูกตรวจด้วย
linter ของโปรเจกต์เหมือนกฎอื่น

## สถานะ

- **ทดสอบแล้ว:** โปรเจกต์ TypeScript ที่ผู้พัฒนารันเอง ได้แก่ Node API, Next.js,
  monorepo Nuxt + NestJS และแอป Next.js + Supabase ที่มีอยู่แล้ว
- **ยังไม่ได้ทดสอบ:** ภาษาอื่น (skill เขียนให้ใช้ได้กับทุก stack และใช้เครื่องมือที่
  โปรเจกต์รันอยู่แล้ว), โหมด small กับเจ้าของจริง, การเปิด issue จาก audit บน
  repository จริง และรอบ readiness กับการ launch จริง (มี eval แล้วที่
  `evals/audit-readiness*`)
- **ไม่ผูกติด** ทุกอย่างอยู่ใน repo ของคุณเป็น ADR, JSON, template และ check
  เอา keel ออกแล้ว CI ก็ยังบังคับกฎต่อ
- **อยู่นอกขอบเขต:** การออกแบบหน้าตา, deploy, infrastructure, การติดตั้ง monitoring
  (รอบ readiness แค่รายงานว่ายังไม่มี) และการ
  แก้ปัญหาความปลอดภัยที่ audit เจอ keel บอกว่าอะไรยังขาด แล้วปล่อยให้คุณตัดสิน
  ส่วน business rule ตัดสินร่วมกับคุณใน `grill` keel ไม่คิดเอง

## ติดตั้ง

**Claude Code** (ติดตั้งเป็น plugin):

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

**agent ค่ายอื่น** อ่านโฟลเดอร์ [Agent Skills](https://agentskills.io)
ชุดเดียวกัน ทางที่เร็วที่สุด:

```bash
npx skills add NakePranob/keel
```

หรือ copy skill เอง เริ่มจาก clone มาไว้ครั้งเดียว:

```bash
git clone https://github.com/NakePranob/keel ~/keel
```

แล้ว copy ไปไว้ในโฟลเดอร์ที่ agent ของคุณอ่าน (สั่งที่ root ของโปรเจกต์):

| Agent | เฉพาะโปรเจกต์นี้ | ทุกโปรเจกต์ |
|---|---|---|
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

ตัวอย่าง Codex เฉพาะโปรเจกต์นี้:

```bash
mkdir -p .agents/skills && cp -R ~/keel/skills/* .agents/skills/
```

Gemini CLI ใช้ link แทน copy ได้ พอ `git pull` ใน `~/keel` ก็อัปเดตตาม:

```bash
gemini skills link ~/keel
```

path พวกนี้เปลี่ยนได้ตามเวอร์ชันของแต่ละค่าย ถ้า skill ไม่ขึ้นให้เช็ก docs เรื่อง
skills ของ agent นั้น ใน Gemini CLI สั่ง `/skills list` เพื่อดูว่าเจออะไรบ้าง

agent ต้องมี shell และ `python3` ส่วน audit จะเปิด issue ด้วย `gh` ถ้ามี keel
พัฒนาและทดสอบบน Claude Code บน agent อื่น skill ทำงานเหมือนกัน ยกเว้น hook ของ
Claude Code ที่ `govern` ติดตั้งให้ ซึ่งจะไม่มีผล แต่ check ใน lint และ CI
ยังทำงานอยู่ แต่ guard เดียวที่กัน agent แก้ record ระหว่างทำงานคือ hook `PreToolUse`
ซึ่งมีเฉพาะ Claude Code นอกนั้น CI กับ branch protection คือสิ่งที่กัน `.conventions/`

## อัปเกรดจาก 1.0

เปลี่ยนชื่อสองอย่าง รวมสองคู่ เพิ่ม skill ใหม่หนึ่งตัว และเปลี่ยนรูปแบบ `rules.json` ชื่อเดิมใช้ไม่ได้แล้ว

- `rules.json` เป็น version 2 ทุกกฎมี `status`: `enforced`, `candidate` หรือ `off`
  enforced ต้องมี ADR ที่คุณรับแล้ว (`Decided-by:`) ไม่มี `evidence` แล้ว ให้เขียนความผิดไว้ใน ADR
  `notApplicable`, `deferred`, `proseOnly` กลายเป็น `off` พร้อมเหตุผล `open` กลายเป็น
  `candidate` ที่มี `proposed` กฎที่เลิกใช้ให้ลบทิ้งแล้ว supersede ADR ของมัน ตารางเทียบทุก key
  อยู่ใน `skills/govern/references/rules-format.md` ก๊อป `prove.py` ใหม่ทับ
  `.conventions/prove.py` เขียน `rules.json` ใหม่ แล้วรันหนึ่งครั้งเพื่อ seal ใหม่ มันจะไม่รับไฟล์
  version 1 และบอก key เก่าที่เหลืออยู่

- `conventions` เปลี่ยนเป็น `govern` ทำหน้าที่ตัดสินวิธีสร้างโค้ดและคุมด้วย check
  พูดว่า "set up conventions" ก็ยังเรียกมันได้ และโฟลเดอร์ `.conventions/` ใช้ชื่อเดิม
  ให้แทน "the conventions skill" ด้วย "the govern skill" ใน `AGENTS.md` และข้อความ
  ใน hook ที่ keel ติดตั้งไว้
- `grill` ใหม่ ตัดสินว่าฟีเจอร์ต้องทำอะไรก่อนวางแผน เป็นเจ้าของ `GLOSSARY.md` และ
  ADR เรื่องกฎธุรกิจ และเขียนไฟล์ฟีเจอร์ใน `docs/specs/` ที่ `spec` เขียนต่อ spec ที่
  เขียนก่อน 2.0 ยังใช้ได้ ส่วนของใหม่ใช้ไฟล์สองส่วนแบบใหม่
- `spec` ไม่บังคับแล้ว ใช้เมื่องานยาวหลาย session หรือต้องให้คุณตัดสินกลางทาง เพิ่ม
  ตาราง ticket สั้นๆ ใต้ไฟล์ฟีเจอร์ ติดป้าย `agent` หรือ `owner` ให้คุณยืนยันการแบ่ง
  งาน และส่งขึ้น tracker เฉพาะเมื่อคุณสั่ง
- `build-unit` เขียน test ที่ fail จาก acceptance criteria ก่อนโค้ด ทั้งงานเพิ่ม unit
  และงานแก้ ไม่ใช่แค่บั๊ก
- `prove` รวมเข้า `govern` (script ย้ายไป `skills/govern/scripts/prove.py`) พูดว่า
  "re-prove" ก็ไปที่ govern ส่วน `.conventions/prove.py` ในโปรเจกต์ไม่กระทบ
- `verify` รวมเข้า `review` ซึ่งรันฟีเจอร์จริงเมื่อผู้ใช้มองเห็นการเปลี่ยนแปลง ให้แทน
  บรรทัด "the verify skill" และ "the prove skill" ใน `AGENTS.md` ด้วย guidance ใน
  `skills/govern/references/record.md`
- `govern` มี setup แบบ **quick** สำหรับโปรเจกต์ที่มีโค้ดแล้ว ยืนยันโครงในข้อความ
  เดียว เขียน `AGENTS.md` พร้อม Flows และยังไม่สร้าง check จนกว่าจะมีคนทำผิดกฎ
  (ตอนนั้น `correct` สร้างให้)

`add-unit` กับ `change-unit` รวมเป็น skill เดียวชื่อ `build-unit` และรับแก้บั๊กที่เจอ
ครั้งแรกด้วย โดยเริ่มจาก repro ที่ fail (ก่อนหน้านี้ไม่มี skill ไหนรับบั๊กครั้งแรก)

- ใน `AGENTS.md` ที่ keel เขียนไว้ ให้แทนสองบรรทัด "Add a unit: the add-unit
  skill." และ "Change a unit, even slightly: the change-unit skill." ด้วย "Add a
  unit, change one even slightly, or fix a bug in one: the build-unit skill."
  (`/keel:build-unit` ใน Claude Code)
- เพิ่มบล็อก "Flows" จาก `skills/govern/references/record.md` ลงใน
  `AGENTS.md` (หรือให้ `govern` ทำให้) บอกลำดับ skill และทางแยกสำหรับงานเล็ก
  บั๊ก และงานที่ยาวหลาย session
- ไม่ต้องแก้อะไรใน `.conventions/`
- `govern` จะหาแหล่งความรู้ของ stack ก่อน (skill ที่ติดตั้งไว้ หรือ docs ทางการ)
  แล้วค่อยถามว่าจะแบ่งโค้ดยังไง และใส่ skill ที่ใช้อ้างอิงไว้ใน "Read first" ของ
  `AGENTS.md`

## อัปเกรดจาก 0.4

keel 1.0 เพิ่ม 6 skill: `spec`, `prove`, `review`, `correct`, `verify`
และ `brief` ไม่ต้องแก้อะไรใน `.conventions/` เพราะ skill ใหม่อ่าน record เดียวกัน

- `prove.py` ย้ายไปอยู่ `skills/prove/scripts/` (2.0 ย้ายต่อไป `skills/govern/scripts/` เดิมอยู่
  `skills/conventions/scripts/`) ตัวที่ก๊อปไว้ที่ `.conventions/prove.py`
  ยังใช้ได้; เวอร์ชันใหม่ให้ก๊อปทับแล้วรันหนึ่งครั้งเพื่อ seal ใหม่
- ตอนนี้ตรวจ rule id ว่าเป็น kebab-case และไม่ซ้ำ สองกฎใช้ id เดียวกัน หรือ id
  มีช่องว่าง/ตัวพิมพ์ใหญ่ จะ fail ตอนรัน prove ครั้งถัดไป; แก้ id ใน
  `rules.json` พร้อมบรรทัด `Rules:` ของ ADR
- ชื่อ skill ไม่เปลี่ยนใน 1.0 ชื่อที่เสนอ (`shape`, `new-unit`, `edit-unit`,
  `reshape`) รอผล trigger matrix ว่า route ดีขึ้นจริงก่อน; ยังไม่ลบชื่อเดิม

## อัปเกรดจาก 0.3

ก๊อป `prove.py` ใหม่ทับ `.conventions/prove.py` รันหนึ่งครั้ง แล้วแก้ตามที่มันรายงาน
ก่อน commit `coverage.json` ใหม่:

- กฎที่บังคับใช้ทุกข้อต้องมี `evidence`: incident, commit, review หรือ test
  ที่ทำให้กฎนี้เกิด พร้อมวันที่ เช่น `{"kind": "commit", "ref": "a1b2c3d",
  "date": "2026-11-01"}` กฎที่ยังไม่มี mistake รองรับให้เป็น `candidate`
  พร้อม `revisit` (ไม่เกิน 366 วัน) ไม่ใช่กฎที่บังคับใช้ และ `test` ref
  ต้องเป็น path ที่มีอยู่จริง
- กฎ `proseOnly` ต้องมี `revisit` เหมือน `deferred`: เหตุผลแบบ prose ต้องถูก
  ต่ออายุหรือบังคับใช้ ไม่ปล่อยไว้ตลอดไป
- กฎที่ไม่ใช้แล้วเป็น `retired` พร้อม `retiredOn` และ `replacedBy` ถ้ามีกฎ
  มาทำแทน; กฎ retired ห้ามมี probe ค้าง ส่วน candidate เก็บ probe ได้ แต่
  ข้อสอบยังไม่ถูก seal จนกว่าจะมี evidence
- `evidence`, `deferred`/`proseOnly` พร้อม `revisit`, `retired`, `retiredOn`
  และ `replacedBy` ถูก seal: แก้แล้ว
  `--verify` fail จนกว่าจะรัน prove ใหม่ ส่วน candidate ยังไม่ถูก seal
  จนกว่าจะมี evidence
- commit ใน `evidence` ต้องมีจริงในประวัติของ repo นี้ (ตรวจด้วย
  `git cat-file`); หลักฐานจากที่อื่นให้ใช้ `incident`, `review` หรือ `test`
  shallow clone ใน CI มองไม่เห็น commit เก่า prove.py จึงข้ามการตรวจนั้น;
  ตั้ง `fetch-depth: 0` ที่ `actions/checkout` เพื่อให้ตรวจได้

## อัปเกรดจาก 0.2

ก๊อป `prove.py` ใหม่ทับ `.conventions/prove.py` รันหนึ่งครั้ง แล้วแก้ตามที่มันรายงาน
ก่อน commit `coverage.json` ใหม่:

- ทุก unit ที่ `units.at` match ต้องมีกฎที่บังคับใช้แตะ: probe อยู่ใน unit นั้น
  หรือมี `covers` ระบุชื่อ unit กฎที่ใช้กับทุก unit (`known-places`, `unit-shape`,
  `no-cycles`) ใส่ `"covers": ["*"]`; unit ที่ตั้งใจไว้ นอกกฎต้องมี `units.exempt` พร้อมเหตุผล
- กฎที่ fail จะพิมพ์ `statement` และ ADR ที่ตัดสินไว้แล้ว agent จึงแก้ได้โดยไม่ต้องเปิด record ก่อน

## อัปเกรดจาก 0.1

ก๊อป `prove.py` ใหม่ทับ `.conventions/prove.py` รันหนึ่งครั้ง แล้วแก้ตามที่มันรายงาน
ก่อน commit `coverage.json` ใหม่:

- `coverage.json` มี seal ต่อกฎแล้ว `--verify` จะ fail ด้วย "has no seals"
  จนกว่าจะรันแบบปกติหนึ่งครั้ง
- ต้องมีกฎ `no-cycles` และ `shared-no-unit-import` (เมื่อตั้ง `units.shared`)
  หรือ mark `notApplicable` พร้อม ADR ที่บอกเหตุผล
- ADR ที่ accepted ต้องมีบรรทัด `Rules:` ระบุ id ของกฎ (หรือ `none`) และ ADR
  ของแต่ละกฎต้องระบุกฎนั้น
- exception ต้องมี `reason` และ `expires` ไม่เกิน 366 วันข้างหน้า หรือ
  `"permanent"` ที่ชี้ไฟล์ ADR ซึ่งระบุ path นั้น
- กฎ `deferred` ต้องมีวัน `revisit` และกฎ `notApplicable`, `deferred`,
  `proseOnly` ห้ามมี probe ค้าง
- template ที่มีโฟลเดอร์ layer ต้องมี `units.layers` และกฎ `layer-<name>`
  ต่อ layer หรือ `"layers": []`
- template ต้องมี `from` (unit หรือแหล่งที่มา พร้อมวันที่เทียบครั้งล่าสุด),
  path `sample` ที่เก็บไว้แม้มี unit จริงแล้ว, `<dir>.md` ที่ระบุทุก layer
  และ placeholder, และ placeholder ยาวอย่างน้อยสามตัวอักษร โฟลเดอร์ layer
  ต้องมีไฟล์ และ legal probe ของกฎ layer ต้องอยู่ใน layer นั้น
- `coverage.json` มีผลของ template เพิ่มขึ้น รัน prove.py หนึ่งครั้งแล้ว commit
- check ที่รันเกิน `timeout` วินาที (ค่าเริ่ม 900) จะถูก kill

## พัฒนา

```bash
claude --plugin-dir .                       # ลองใช้ใน session เดียว
claude plugin validate . --strict
python3 skills/govern/scripts/test_prove.py
python3 skills/audit/scripts/test_scan.py
python3 tools/skill-size.py
python3 tools/trigger_matrix.py --fixture <project dir> --runs 1
python3 tools/stale-claims.py
```

CI รันชุดนี้ทุก push และ pull request (`.github/workflows/ci.yml`)
trigger eval ต้องชี้โปรเจกต์จริง:
`python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>`
behavioural eval ต้องใช้ Claude Code 2.1.269+ และมีการเรียกโมเดล:
`claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1`

## License

[MIT](LICENSE)
