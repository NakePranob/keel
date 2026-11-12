import { test } from "node:test";
import assert from "node:assert/strict";
import { totalSatang } from "./cart.ts";

test("sums lines", () => {
  assert.equal(totalSatang([{ productId: "p1", qty: 2 }], false), 9000);
});
