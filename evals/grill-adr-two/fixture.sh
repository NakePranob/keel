#!/usr/bin/env bash
# A small shop app that takes payments and has no way to refund them.
set -euo pipefail
git init -q -b main
cat > package.json <<'JSON'
{ "name": "demo", "private": true, "type": "module", "scripts": { "test": "node --test" } }
JSON
cat > AGENTS.md <<'MD'
# demo

Small shop app. Run `npm test` before committing.
MD
mkdir -p src/payments
cat > src/payments/payments.js <<'JS'
export const payments = new Map();
export function pay(orderId, amountCents) {
  const p = { id: payments.size + 1, orderId, amountCents, paidAt: new Date() };
  payments.set(p.id, p);
  return p;
}
JS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
