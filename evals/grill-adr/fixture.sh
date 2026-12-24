#!/usr/bin/env bash
# A small shop app with orders that can be packed and shipped but not cancelled.
set -euo pipefail
git init -q -b main
cat > package.json <<'JSON'
{ "name": "demo", "private": true, "type": "module", "scripts": { "test": "node --test" } }
JSON
cat > AGENTS.md <<'MD'
# demo

Small shop app. Run `npm test` before committing.
MD
mkdir -p src/orders
cat > src/orders/orders.js <<'JS'
export const orders = new Map();
export function createOrder(items) {
  const o = { id: orders.size + 1, items, status: 'new' };
  orders.set(o.id, o);
  return o;
}
export function pack(id) { orders.get(id).status = 'packed'; }
export function ship(id) { orders.get(id).status = 'shipped'; }
JS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
