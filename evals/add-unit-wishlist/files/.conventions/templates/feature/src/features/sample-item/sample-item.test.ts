import { test } from "node:test";
import assert from "node:assert/strict";
import { findSampleItem } from "./sample-item.ts";

test("finds an item by id", () => {
  assert.equal(findSampleItem("s1")?.name, "Example");
});
