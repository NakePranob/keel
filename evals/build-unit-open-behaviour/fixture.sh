#!/usr/bin/env bash
# A project with a recorded Structure and a model unit, so the only thing
# missing for a new feature is what it must do.
set -euo pipefail
git init -q -b main
cat > package.json <<'JSON'
{ "name": "demo", "private": true, "type": "module", "scripts": { "test": "node --test" } }
JSON
cat > AGENTS.md <<'MD'
# demo

## Structure
Each unit is one folder in `src/` with `index.js` and `index.test.js`.
Copy a new one from: `src/orders/`.

## Rules
1. Tests use `node:test` and enter through the unit's `index.js`.
MD
mkdir -p src/orders
cat > src/orders/index.js <<'JS'
const rows = [];
export function placeOrder(customerEmail, totalCents) {
  const order = { id: rows.length + 1, customerEmail, totalCents, status: 'placed' };
  rows.push(order);
  return order;
}
export function markShipped(id) {
  const o = rows.find((r) => r.id === id);
  o.status = 'shipped';
  return o;
}
JS
cat > src/orders/index.test.js <<'JS'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { placeOrder, markShipped } from './index.js';
test('an order starts placed and can be shipped', () => {
  const o = placeOrder('a@example.com', 1000);
  assert.equal(o.status, 'placed');
  assert.equal(markShipped(o.id).status, 'shipped');
});
JS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
