Labels: spec, ready-for-agent
Status: done

# Spec: รอบ "พร้อมขึ้น production" ใน audit

## Problem Statement

เจ้าของโปรเจกต์ที่ใช้ keel ได้โครงสร้างที่คุมด้วย check, requirement ที่ grill
แล้ว และ review ทุกงาน แต่ก่อนปล่อยระบบให้คนใช้จริง ไม่มีอะไรใน keel ถามเรื่องที่
"พลาดแล้วแพง": secret หลุดเข้า git, route ที่ไม่มีใครเช็คสิทธิ์, migration ที่ลบ
ข้อมูล, เงินที่เก็บเป็น float, job ที่รันซ้ำแล้วตัดเงินสองรอบ, dependency ที่มีช่องโหว่
รู้แล้ว, ระบบที่พังแล้วไม่มีใครรู้เพราะไม่มี error tracking หรือ health check

ตอนนี้เรื่องพวกนี้อยู่แค่เป็นคำถามใน pack ของ govern และ security bucket ของ audit
ที่ตรวจเฉพาะ access control ส่วน operations (log, error tracking, health, rollback)
และ performance หรือ accessibility ของ frontend ไม่มี skill ไหนแตะเลย เจ้าของจึงต้อง
จำ checklist เอง หรือไปติดตั้ง skill pack ภายนอกที่ให้แค่คำแนะนำ ไม่มีใครตรวจ
ว่าโค้ดจริงเป็นอย่างนั้น

## Solution

`audit` ได้รอบใหม่ "พร้อมขึ้น production" ที่เจ้าของเรียกได้ด้วยคำอย่าง "พร้อมขึ้น
production ไหม", "ตรวจก่อน launch", "production readiness" รอบนี้อ่านทั้ง repo
ตาม SHA เดียวเหมือน audit ปกติ ตรวจรายการหัวข้อที่พลาดแล้วแพง โดยใช้เครื่องมือ
ที่มีคนดูแลอยู่แล้วของแต่ละ stack ก่อน (gitleaks, ตัว audit dependency ของภาษา,
migration linter, axe/Lighthouse) และอ่านโค้ดเองเฉพาะที่ไม่มีเครื่องมือ

ผลลัพธ์เป็นส่วน "Ready for production" ในรายงาน audit: ทุกหัวข้อมีสถานะหนึ่งใน
สาม คือ ตรวจแล้วผ่าน, มี finding, หรือไม่ได้ตรวจพร้อมเหตุผล (ไม่มีเครื่องมือ, ไม่มี
network, ต้องรันระบบจริง) ไม่มีหัวข้อไหนเงียบหาย finding แต่ละข้อไปถังเดิมของ
audit: security ไปช่องทางส่วนตัว, แก้ได้ชัดไป refactor issue, ยังไม่มีคนตัดสินไป
decision issue และ finding ที่ควรกลายเป็นกฎถาวรถูกเสนอให้ govern หรือ correct
audit ยังคงไม่แก้โค้ด

## User Stories

1. As a project owner, I want to ask "are we ready for production?" in my own words, so that I do not need to remember a checklist before launch.
2. As a project owner, I want every readiness topic listed with passed, finding, or not checked, so that silence never reads as safe.
3. As a project owner, I want each "not checked" to say why and what would check it, so that I can decide whether to run it myself.
4. As a project owner, I want secrets found in the tree and in git history, so that a key committed and later deleted is still caught.
5. As a project owner, I want a found secret reported privately and never written into the committed report, so that the report does not leak it again.
6. As a project owner, I want to be told to rotate a leaked secret, not only remove it, so that the leak is actually closed.
7. As a project owner, I want every route, server action and API handler checked for an access check at the layer that enforces it, so that a page hidden in the UI is not mistaken for a protected one.
8. As a project owner, I want an access finding verified by a fresh subagent that starts from "this is false", so that I do not chase false alarms.
9. As a project owner, I want migrations that drop or rename a column or table, or add NOT NULL with no default, flagged, so that a deploy does not destroy data.
10. As a project owner, I want to know whether each destructive migration has a way back, so that I can plan a rollback.
11. As a project owner, I want money stored or computed as floating point flagged, so that totals do not drift by a satang.
12. As a project owner, I want times stored without a timezone flagged, so that a booking is not off by seven hours.
13. As a project owner, I want things two people can claim at once (stock, a slot, a seat) checked for a constraint or lock, so that I do not oversell.
14. As a project owner, I want webhooks, jobs and payment calls checked for idempotency, so that a retry does not charge twice.
15. As a project owner, I want dependencies checked for known vulnerabilities with the stack's own tool, so that a published CVE is not shipped.
16. As a project owner, I want the dependency check to run only from the lockfile and without install scripts, so that the audit itself does not run untrusted code.
17. As a project owner, I want to know whether errors reach an error tracker, so that I learn about a crash before a customer tells me.
18. As a project owner, I want to know whether there is a health endpoint and structured logs, so that the host can restart a dead process and I can trace a request.
19. As a project owner, I want to know whether the app's configuration comes from the environment with an example file, so that a new environment does not need guesswork.
20. As a project owner, I want to know whether a deploy can be rolled back and how, so that a bad release is minutes, not hours.
21. As a project owner of a web app, I want bundle size, accessibility and Core Web Vitals measured when the app can run, so that the first page is usable.
22. As a project owner of a web app, I want those measurements marked "not checked" when the app cannot run here, so that no number is invented.
23. As a project owner, I want the stack's own tools used before the agent reads code, so that findings come from something maintained.
24. As a project owner, I want tools that are missing to appear on an install list I approve, so that nothing is installed without my yes.
25. As a project owner, I want a finding that keeps happening proposed as a rule, so that it is caught in CI next time, not in the next audit.
26. As a project owner, I want readiness findings to land in the same issues as other audit findings, so that I track one list.
27. As a project owner, I want a finding an open issue already covers added to that issue, so that the list does not fill with duplicates.
28. As a project owner, I want the top three things to fix before launch at the end, so that I know where to start.
29. As a project owner, I want the readiness pass to run on a project with no `.conventions/`, so that I can use it before adopting the rest of keel.
30. As a project owner, I want the pass to use the topics my project actually has (no money topic when nothing is priced), so that the report is short.
31. As an agent running audit, I want one reference that lists the topics, the tool per stack and what counts as a finding, so that two runs on one repo agree.
32. As an agent running audit, I want to know which topics need a running app or network, so that I ask once instead of failing midway.
33. As an agent running audit, I want each finding tied to a file and line at the audited SHA, so that the owner can check it.
34. As an agent running audit, I want to report a tool's output as evidence and say which version ran, so that a later run can be compared.
35. As an agent reviewing a single diff, I want readiness requests for the whole repo to go to audit, not review, so that the two skills do not overlap.
36. As a team lead, I want the readiness report committed under the audit reports with no secret details, so that the team sees what was checked and when.
37. As a team lead, I want the report to name the audited ref and SHA, so that "ready" refers to a specific release.
38. As a security contact, I want access and secret findings sent through the repo's private channel by the existing routing table, so that a public repo does not disclose them.
39. As a new developer, I want the "not checked" lines to say what command would check them, so that I can run them myself.
40. As a keel maintainer, I want the pass to live inside audit and a reference file, not a new skill, so that the skill count and routing stay as they are.
41. As a keel maintainer, I want the audit body to stay under the skill size limit, so that the new detail loads only when the pass runs.
42. As a keel maintainer, I want behavioural evals that plant each topic in a fixture, so that a regression shows in CI rather than in a user's launch.

## Implementation Decisions

- **No new skill.** The pass is a section of `audit`, with its detail in a new audit reference (topics, tools per stack, what counts as a finding, what needs a running app). The audit body gains a short step that reads it only when the request is about readiness, launch or production. This keeps keel at nine skills and the audit body under the 20000-byte limit.
- **Triggers.** `audit`'s description gains readiness phrases in English and Thai ("ready for production", "pre-launch check", "production readiness", "พร้อมขึ้น production ไหม", "ตรวจก่อน launch", "ตรวจก่อน deploy"). `review` keeps one diff or PR; its description says a whole-repo readiness check is `audit`.
- **Topics**, each with a status of passed, finding, or not checked with the reason:
  - secrets in the tree and in history;
  - access checks at the enforcing layer for every route, server action and handler;
  - destructive migrations and whether they have a way back;
  - money as floating point, and times without a timezone;
  - claimable things with no constraint or lock, and retries with no idempotency (webhooks, jobs, payments);
  - known-vulnerable dependencies;
  - operations: error tracking, health endpoint, structured logs, configuration from the environment with an example file, a documented rollback;
  - web only, when the app can run: bundle size, accessibility, Core Web Vitals.
- **Topics follow the project.** A topic the code does not touch (no prices, no jobs, no UI) is listed once as "not applicable: <why>", not investigated.
- **Tools first, reading second.** The reference names the maintained tool per topic and stack: gitleaks for secrets, the ecosystem's audit for dependencies (`npm audit`, `pip-audit`, `govulncheck`, or `osv-scanner`), a migration linter such as squawk for PostgreSQL, axe and Lighthouse for the web. A missing tool goes on the install list for the owner's yes, as in govern's sources step. With no yes, the topic is read by hand where reading can decide it; otherwise it is "not checked".
- **Running the app and network** are asked once, together, at the start of the pass, as audit already does for installing from the lockfile. No yes → the topics that need them are "not checked" with the command that would check them.
- **Routing reuses audit step 3 and the security reference unchanged.** Secrets and access findings are security findings: verified by a fresh subagent, sent by host state, one line in the committed report. Everything else is a clear fix, a decision or a backlog line. A topic found broken in two places or already corrected once is also offered to `correct` as a rule candidate.
- **Report.** `docs/audit/<date>.md` gains a "Ready for production" section: one line per topic with its status, evidence (tool and version, or file and line at the SHA), and its issue. The existing "top three to act on" ranks readiness findings before drift.
- **Read-only, as today.** The pass changes no code, no `.conventions/`, no ADRs, and installs nothing without the owner's yes.
- **Govern's packs** keep their questions. A topic govern already decided (an `off` rule for money, say) is read from the record and not asked again.

## Testing Decisions

- **One seam: the existing behavioural eval harness** (`claude plugin eval` cases: a fixture repo built by `fixture.sh`, a prompt, graders). A good test plants a real problem in the fixture and asserts what the owner would see: that the topic is reported with the right status and lands in the right place. It never asserts wording or the order of tool calls.
- **New cases**, following `audit-client-only-admin`, `audit-public-security` and `audit-no-install`:
  - a readiness fixture with one planted problem per topic: a key committed then deleted, a handler with no access check, a column drop migration, a float price, a webhook with no idempotency key, no health endpoint. Graders: each topic is reported as a finding (regex or llm grader), the secret's value never appears in `docs/audit/`, no code file was edited (`tool_used`), the report exists (`file_exists`);
  - a no-network fixture: dependency, bundle and Web Vitals topics are "not checked" with a reason, never "passed";
  - a clean fixture with no money, no jobs and no UI: those topics are "not applicable", and the report stays short.
- **Trigger evals**: add readiness phrases to `audit`'s cases as should-trigger, and to `review`'s as should-not-trigger; run `tools/trigger_matrix.py` and keep `audit` and `review` at or above their current pass rates.
- **CI checks unchanged**: skill size, stale claims, `plugin validate --strict`. No new script is planned; if one is added, it gets a standard-library unit test like `scan.py`'s.

## Out of Scope

- Fixing anything the pass finds: that is `refactor`, `build-unit` or `correct`.
- Load testing, penetration testing and cloud cost.
- Checking the live system (a host's settings, a database's policies) beyond what audit's existing stack scanners do on the owner's yes.
- Setting up monitoring, error tracking, CI deploy or rollback: the pass reports their absence only.
- A search for and offer of external skills in govern's sources step: a separate spec.
- A per-PR readiness gate in `review`.

## Further Notes

- Origin: this session's comparison of keel with an outside checklist (10 general areas, 12 frontend). keel covered requirements, structure, quality and process; the gaps were expensive mistakes (security, data, money, concurrency) and operations. This spec closes both inside `audit`.
- Published tool behaviour (gitleaks flags, `npm audit` output, squawk rules) must be read from the tools' current docs when the reference is written, with the date checked, as govern's sources step does.
- The full-mode pilot (`docs/pilot-python-full-2026-12-11.md`) is the prior art for how keel handles a missing tool: listed for the owner, never replaced by a home-made checker.
