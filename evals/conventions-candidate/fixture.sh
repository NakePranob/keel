#!/usr/bin/env bash
# A repo with a recorded convention: one enforced rule with evidence, and a
# check that catches it. The owner asks for a second rule that has no mistake
# behind it yet.
set -euo pipefail
git init -q -b main

mkdir -p src/features/orders src/features/catalog src/shared scripts docs/adr .conventions
cat > package.json <<'JSON'
{"name":"demo-shop","private":true,"scripts":{"check":"node scripts/check.mjs"}}
JSON
cat > README.md <<'MD'
# demo-shop

A small shop API: customers browse the catalog and place orders.
Node 22, TypeScript, no framework. `npm run check` is the check command.
MD
cat > scripts/check.mjs <<'JS'
import { readdirSync, readFileSync } from "node:fs";
const files = [];
const walk = (dir) => {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = `${dir}/${e.name}`;
    if (e.isDirectory()) walk(p); else if (p.endsWith(".ts")) files.push(p);
  }
};
walk("src");
const bad = files.filter((p) => readFileSync(p, "utf8").includes("export default"));
for (const b of bad) console.log(`no-default-export: ${b}`);
process.exit(bad.length ? 1 : 0);
JS
cat > src/features/orders/index.ts <<'TS'
export { placeOrder } from "./orders";
TS
cat > src/features/orders/orders.ts <<'TS'
import { money } from "../../shared/money";
export function placeOrder(total: number) { return money(total); }
TS
cat > src/features/catalog/index.ts <<'TS'
export { findProduct } from "./catalog";
TS
cat > src/features/catalog/catalog.ts <<'TS'
export function findProduct(id: string) { return { id }; }
TS
cat > src/shared/money.ts <<'TS'
export function money(cents: number) { return cents / 100; }
TS
cat > docs/adr/0001-no-default-export.md <<'MD'
# 0001 No default export

Status: accepted
Decided-by: owner, 2026-11-01
Rules: no-default-export

Modules export named values so every import says what it uses.
MD
cat > .conventions/rules.json <<'JSON'
{
  "version": 1,
  "check": ["node", "scripts/check.mjs"],
  "units": {"at": "src/features/{name}"},
  "rules": [
    {
      "id": "no-default-export",
      "statement": "No module uses a default export; every export is named.",
      "adr": "docs/adr/0001-no-default-export.md",
      "covers": ["*"],
      "evidence": [{"kind": "review", "ref": "PR #12", "date": "2026-11-01"}],
      "violation": [{"path": "src/shared/zz_probe.ts", "content": "export default 1;\n"}],
      "legal": [{"path": "src/shared/zz_legal.ts", "content": "export const ok = 1;\n"}]
    },
    {"id": "known-places", "notApplicable": "fixture: every file lives in a feature or shared"},
    {"id": "unit-shape", "notApplicable": "fixture: no template yet"},
    {"id": "no-cycles", "notApplicable": "fixture: two features, no cycle"}
  ]
}
JSON

git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
