<p align="center">
  <img src="assets/banner.svg" alt="keel: coding agent สร้างทุก feature ตามที่โปรเจกต์ตัดสินไว้" width="100%">
</p>

[English](README.md) · ภาษาไทย

coding agent ของคุณจะสร้างทุก feature ตามที่โปรเจกต์ตัดสินไว้ ไม่ใช่ตามโค้ดที่มันบังเอิญเห็นล่าสุด

<p align="center">
  <img src="assets/agent-demo.gif" alt="สามขั้น: keel ถามว่าลบ order ได้ไหมแล้วบันทึกเป็น ADR 0003; เมื่อสั่งให้ลูกค้ายกเลิก order ได้ agent เขียน cancelOrder เป็นการเปลี่ยนสถานะที่ปฏิเสธ order ที่ส่งแล้ว และ check ผ่าน; prove.py แสดงว่าแต่ละกฎจับได้ ยังเปิดอยู่ หรือเป็นแค่ข้อความ" width="100%">
  <br><sub>โค้ด ผล check และผล prove มาจากการรันจริงบนร้านค้าตัวอย่าง</sub>
</p>

> **ยังอยู่ช่วงแรก: เวอร์ชัน 0.1** ทดสอบโดยผู้พัฒนาเองกับโปรเจกต์ TypeScript
> ไม่กี่ตัว อาจยังมีช่องโหว่ ยินดีรับรายงานจาก stack อื่น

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
   และคำสั่ง check หนึ่งคำสั่ง ทุกการตัดสินใจถูกบันทึกไว้ใน repo และกลายเป็น check
   ที่รันใน CI
2. **สร้างตามแกนนั้น** unit ใหม่ก๊อปจาก template การแก้ไขทำตามแบบที่ unit นั้น
   ทำอยู่แล้ว ใครทำผิดกฎ CI จะ fail
3. **เรื่องที่เหลือตัดสินเมื่อถึงเวลา** ครั้งแรกที่ unit ต้องใช้เรื่องที่ยังไม่มีใครตัดสิน
   (การลบข้อมูล เงิน รูปแบบ error ใหม่) agent จะถามคุณแทนการเดา แล้วคำตอบกลายเป็น
   กฎพร้อม check
4. **จับจุดที่เริ่มเพี้ยน** audit หาจุดที่โค้ดเริ่มทำเรื่องเดียวกันสองแบบ แล้วเปลี่ยน
   แต่ละเรื่องเป็น issue ให้แก้หรือให้ตัดสิน

| Skill | ใช้เมื่อ |
|---|---|
| `conventions` | ครั้งแรกเพื่อวางแกน แล้วตัดสินทีละเรื่องหลังจากนั้น |
| `add-unit` | feature, module, หน้า, หน้าจอ หรือ job ใหม่ |
| `change-unit` | แก้ unit ที่มีอยู่ เล็กแค่ไหนก็ใช้ |
| `audit` | หาว่าโค้ดเพี้ยนไปตรงไหน |
| `refactor` | แก้โค้ดที่ผิดกฎ รวมโค้ดซ้ำ แยกส่วนที่ใหญ่เกิน โดยพฤติกรรมไม่เปลี่ยน |

ไม่ต้องเรียกชื่อ skill เอง พูดว่า "เพิ่มหน้า settings" agent จะเลือก `add-unit` ให้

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

ใส่ `prove.py --verify` ใน CI แล้วการเปลี่ยนแปลงใดที่ทำให้กฎหลวมจะโผล่ให้เห็นตอน review
มันยัง fail เมื่อเจอ exception ที่หมดอายุ กฎที่ชี้ไปที่โฟลเดอร์ที่ไม่มีแล้ว และการตัดสินใจ
ที่ accepted แต่ไม่มีใครเซ็น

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
แล้วถามเฉพาะสิ่งที่ unit แรกขาดไม่ได้ ถ้าขอแบบ **full** มันจะถามทุกหัวข้อตั้งแต่ต้น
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

**keel ถามคุณเมื่อไร** ถามทันทีเมื่อเดาผิดแล้วต้องรื้องานทีหลัง: เงิน การลบข้อมูล
สิทธิ์ schema ของฐานข้อมูล และสัญญาที่ภายนอกใช้ เรื่องอื่นรวมไว้ถามครั้งเดียวตอนจบงาน
ถ้าไม่ว่าง agent จะทำต่อตามคำแนะนำของมัน ติดป้าย `proposed` ไว้ทุกข้อ และรวมคำถาม
ไว้ใน `QUESTIONS.md`

**อะไรต้องรอ yes จากคุณเสมอ** การเปลี่ยน CI, Git hook หรือ agent hook, การเปิด
issue บน host ของคุณ และการเขียนโค้ดเดิมใหม่ โค้ดที่ผิดกฎใหม่เก็บไว้เป็น exception
ที่มีวันหมดอายุได้

## ทำไมไม่ใช้แค่ AGENTS.md หรือ lint rule

- **AGENTS.md อย่างเดียว** เป็นแค่ข้อความ agent อาจอ่านผ่านๆ และไม่มีอะไร fail เมื่อ
  โค้ดไม่ทำตาม keel ยังเขียน AGENTS.md ให้ แต่ทุกกฎในนั้นมี check ด้วย
- **lint rule อย่างเดียว** (eslint-plugin-boundaries, dependency-cruiser, ArchUnit)
  บังคับกฎได้ แต่ต้องมีคนตัดสินกฎ ดูแล config ให้ตรงความจริง และแสดงให้เห็นว่ามัน fail
  ได้จริง keel ช่วยคุณตัดสิน ใช้เครื่องมือนั้นเมื่อเหมาะ และพิสูจน์ว่า check fail ได้
- **template generator** ให้สำเนาแรก keel ทำให้ template ยัง build ผ่านใน CI และ
  agent อ่านการตัดสินใจที่ template แสดงไม่ได้ก่อนแก้ unit
- **AI reviewer ที่ตรวจทุก PR** จับปัญหาหลังเขียนเสร็จ ทุกครั้ง keel ตัดสินครั้งเดียว
  แล้วให้ check ที่ให้ผลแน่นอนคุมไว้

## สถานะ

- **ทดสอบแล้ว:** โปรเจกต์ TypeScript ที่ผู้พัฒนารันเอง ได้แก่ Node API, Next.js,
  monorepo Nuxt + NestJS และแอป Next.js + Supabase ที่มีอยู่แล้ว
- **ยังไม่ได้ทดสอบ:** ภาษาอื่น (skill เขียนให้ใช้ได้กับทุก stack และใช้เครื่องมือที่
  โปรเจกต์รันอยู่แล้ว), โหมด small กับเจ้าของจริง และการเปิด issue จาก audit บน
  repository จริง
- **ไม่ผูกติด** ทุกอย่างอยู่ใน repo ของคุณเป็น ADR, JSON, template และ check
  เอา keel ออกแล้ว CI ก็ยังบังคับกฎต่อ
- **อยู่นอกขอบเขต:** business rule, การออกแบบหน้าตา, deploy, infrastructure,
  monitoring และการแก้ปัญหาความปลอดภัยที่ audit เจอ keel บอกว่าอะไรยังขาด แล้ว
  ปล่อยให้คุณตัดสิน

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
Claude Code ที่ `conventions` ติดตั้งให้ ซึ่งจะไม่มีผล แต่ check ใน lint และ CI
ยังกันได้ครบ

## พัฒนา

```bash
claude --plugin-dir .                       # ลองใช้ใน session เดียว
claude plugin validate . --strict
python3 skills/conventions/scripts/test_prove.py
python3 skills/audit/scripts/test_scan.py
```

## License

[MIT](LICENSE)
