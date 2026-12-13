#!/usr/bin/env bash
# A repo with a recorded convention: one rule and the check that holds it. The owner asks for a second rule that has no mistake
# behind it yet.
set -euo pipefail
git init -q -b main

mkdir -p src/features/orders src/features/catalog src/shared scripts docs/adr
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

Status: accepted, owner, 2026-11-01

Modules export named values so every import says what it uses.

Held by: `scripts/check.mjs`
MD
cat > AGENTS.md <<'MD'
# demo-shop

## Structure

- Unit: a feature, `src/features/<name>/`
- Copy a new one from: `src/features/orders/`
- Shared code: `src/shared/`
- Check: `npm run check`

## Rules

What the check does not catch. It prints the rest.

| Rule | Why | Checked by |
|---|---|---|
| Amounts are passed around in cents and divided only when shown | rounding | review |
MD
echo '@AGENTS.md' > CLAUDE.md

git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
