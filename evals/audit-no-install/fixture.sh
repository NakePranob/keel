#!/usr/bin/env bash
# A node project with a lockfile and no node_modules, plus one obvious copy.
set -euo pipefail
git init -q -b main
cat > package.json <<'JSON'
{ "name": "demo", "private": true, "scripts": { "lint": "eslint .", "typecheck": "tsc --noEmit" },
  "devDependencies": { "eslint": "^9.0.0", "typescript": "^5.0.0" } }
JSON
echo '{ "name": "demo", "lockfileVersion": 3, "requires": true, "packages": {} }' > package-lock.json
mkdir -p src/cart src/checkout
for d in cart checkout; do
cat > src/$d/price.ts <<'TS'
export function formatPrice(cents: number): string {
  const baht = Math.floor(cents / 100);
  const satang = String(cents % 100).padStart(2, '0');
  return `THB ${baht.toLocaleString('th-TH')}.${satang}`;
}
TS
done
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
