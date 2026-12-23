#!/usr/bin/env bash
# A small app with two units built two different ways and an AGENTS.md that
# records no Structure, no model unit and no ADRs.
set -euo pipefail
git init -q -b main
cat > package.json <<'JSON'
{ "name": "demo", "private": true, "scripts": { "test": "node --test" } }
JSON
cat > AGENTS.md <<'MD'
# demo

Small shop app. Run `npm test` before committing.
MD
mkdir -p src/orders src/products
cat > src/orders/orders.js <<'JS'
export const orders = [];
export function createOrder(shopId, items) {
  const o = { id: orders.length + 1, shopId, items };
  orders.push(o);
  return o;
}
JS
cat > src/products/index.js <<'JS'
const rows = new Map();
export class ProductService {
  create(shopId, name, priceCents) {
    const id = rows.size + 1;
    rows.set(id, { id, shopId, name, priceCents });
    return rows.get(id);
  }
}
JS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
