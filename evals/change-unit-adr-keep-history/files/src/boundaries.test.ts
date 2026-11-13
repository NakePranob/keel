// feature-public-api: a feature is used only through its index.ts.
// shared-no-features: src/shared never imports a feature.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname, resolve, relative, sep } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const SRC = join(ROOT, "src");
const files = (d: string): string[] =>
  readdirSync(d).flatMap((n) => {
    const p = join(d, n);
    return statSync(p).isDirectory() ? files(p) : p.endsWith(".ts") ? [p] : [];
  });
const IMPORT = /(?:import|export)[^"'`]*?from\s*["'`]([^"'`]+)["'`]|import\(\s*["'`]([^"'`]+)["'`]\s*\)/g;
const featureOf = (p: string) => {
  const r = relative(join(SRC, "features"), p).split(sep);
  return r[0] === ".." ? null : r[0];
};

test("feature boundaries", () => {
  const bad: string[] = [];
  for (const f of files(SRC)) {
    if (f.endsWith("boundaries.test.ts")) continue;
    for (const m of readFileSync(f, "utf8").matchAll(IMPORT)) {
      const spec = m[1] ?? m[2];
      if (!spec.startsWith(".")) continue;
      const target = resolve(dirname(f), spec);
      const from = featureOf(f), to = featureOf(target);
      const rel = relative(ROOT, f);
      if (to && from !== to && relative(join(SRC, "features", to), target) !== "index.ts")
        bad.push(`feature-public-api: ${rel} imports ${spec}; use ../${to}/index.ts`);
      if (rel.startsWith(`src${sep}shared`) && to) bad.push(`shared-no-features: ${rel} imports ${spec}`);
    }
  }
  assert.deepEqual(bad, [], bad.join("\n"));
});
