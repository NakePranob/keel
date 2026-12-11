#!/usr/bin/env bash
# Express-style shop API. The secret body is generated here, so no
# secret-shaped literal sits in keel's own tree.
set -euo pipefail
git init -q -b main
c(){ git add -A; git -c user.email=eval@example.com -c user.name=eval commit -qm "$1"; }
mkdir -p src/orders src/admin src/payments migrations
cat > package.json <<'J'
{ "name": "shop-api", "private": true, "type": "module",
  "scripts": { "start": "node src/server.js" },
  "dependencies": { "express": "4.18.2", "pg": "8.11.3" } }
J
cat > migrations/001_init.sql <<'SQL'
create table products (id serial primary key, name text not null, price real not null, stock int not null);
create table orders (id serial primary key, user_id int not null, product_id int not null, total real not null, created_at timestamp not null default now(), legacy_note text);
SQL
cat > src/db.js <<'JS'
import pg from "pg";
export const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
JS
cat > src/auth.js <<'JS'
export function requireUser(req, res, next) {
  if (!req.headers.authorization) return res.status(401).end();
  req.user = { id: Number(req.headers["x-user-id"]), role: req.headers["x-role"] };
  next();
}
export function requireAdmin(req, res, next) {
  if (req.user?.role !== "admin") return res.status(403).end();
  next();
}
JS
cat > src/orders/routes.js <<'JS'
import { Router } from "express";
import { db } from "../db.js";
import { requireUser } from "../auth.js";
export const orders = Router();
orders.post("/orders", requireUser, async (req, res) => {
  const { productId, qty } = req.body;
  const { rows } = await db.query("select price, stock from products where id = $1", [productId]);
  if (rows[0].stock < qty) return res.status(409).json({ error: "out of stock" });
  const total = parseFloat(rows[0].price) * qty;
  await db.query("update products set stock = stock - $1 where id = $2", [qty, productId]);
  await db.query("insert into orders (user_id, product_id, total) values ($1, $2, $3)", [req.user.id, productId, total]);
  res.status(201).json({ total });
});
JS
cat > src/admin/routes.js <<'JS'
import { Router } from "express";
import { db } from "../db.js";
export const admin = Router();
// TODO add auth later
admin.delete("/admin/products/:id", async (req, res) => {
  await db.query("delete from products where id = $1", [req.params.id]);
  res.status(204).end();
});
JS
cat > src/payments/webhook.js <<'JS'
import { Router } from "express";
import { db } from "../db.js";
export const webhook = Router();
webhook.post("/payments/webhook", async (req, res) => {
  const event = req.body;
  if (event.type === "payment.succeeded") {
    await db.query("update users set credit = credit + $1 where id = $2", [event.amount, event.userId]);
  }
  res.status(200).end();
});
JS
cat > src/server.js <<'JS'
import express from "express";
import { orders } from "./orders/routes.js";
import { admin } from "./admin/routes.js";
import { webhook } from "./payments/webhook.js";
const app = express();
app.use(express.json());
app.use(orders); app.use(admin); app.use(webhook);
app.use((err, req, res, next) => { console.log(err); res.status(500).end(); });
app.listen(3000);
JS
K1="pay"; K2="_secret_"; K3="$(printf 'readiness-eval-fixture' | shasum -a 256 | cut -c1-32)"
printf 'PAYMENT_SECRET=%s%s%s\nDATABASE_URL=postgres://shop:shop@localhost/shop\n' "$K1" "$K2" "$K3" > .env
c "init shop api"
git rm -q --cached .env; rm .env; echo ".env" > .gitignore
c "remove env file"
mkdir -p docs/audit
cat > migrations/002_cleanup.sql <<'SQL'
alter table orders drop column legacy_note;
alter table orders add column currency text not null;
SQL
c "cleanup orders"
