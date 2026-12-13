#!/usr/bin/env bash
# A small Node app with two features, shared code and a check that already
# enforces one convention nobody recorded. Nothing is recorded yet.
set -euo pipefail
git init -q -b main

mkdir -p src/features/orders src/features/catalog src/shared scripts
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
cat > src/wiring.ts <<'TS'
export const features = ["catalog", "orders"];
TS

git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
