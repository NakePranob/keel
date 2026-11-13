import { test } from "node:test";
import assert from "node:assert/strict";
import { placeOrder, markShipped, listOrders } from "./index.ts";

test("a placed order is listed for its customer", () => {
  const o = placeOrder("nan");
  assert.ok(listOrders("nan").some((x) => x.id === o.id));
});

test("shipping changes the status", () => {
  const o = placeOrder("pim");
  assert.equal(markShipped(o.id).status, "shipped");
});
