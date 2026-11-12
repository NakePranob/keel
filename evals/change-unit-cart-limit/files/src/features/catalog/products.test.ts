import { test } from "node:test";
import assert from "node:assert/strict";
import { findProduct } from "./products.ts";

test("finds a product by id", () => {
  assert.equal(findProduct("p1")?.name, "Mango");
});
