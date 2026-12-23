# Tool hints

Only what the model is likely to get wrong. Which linter holds which rule, in
any language, is not listed here: you know the tools. Read the tool's current
docs and `--version` before writing any config, and record what you checked in
a comment beside the check. checked 2026-11; the bullets below come from eval
runs on 2026-11-14.

semgrep covers many rules in any language, but it is a new tool: use it only
when the project already runs it.

- Dot folders: many tools skip them silently (Go's `./...`, `**` globs in
  ESLint, eslint-plugin-boundaries and dependency-cruiser). A rule then
  matches nothing there and still passes. A project that keeps its templates
  in one names the path explicitly.
- A commit-msg hook is seen failing by piping a bad and a good message to
  it; no commit is needed.
- typescript-eslint caps the TypeScript version it supports; the newest
  TypeScript may be outside it. Check its peer range before picking.
- eslint-plugin-boundaries 7 reports nothing for `.ts` files until
  `import/resolver` is configured; seeing it fail shows this at once.
- `nest new` 12 sets up oxlint, which has no `no-restricted-syntax` or
  `no-restricted-paths`; restricted syntax needs ESLint or a short test.
- Generators (`nest new`, `create-next-app`, `create-nuxt`) may write
  `AGENTS.md` or config with claims about the project; read them, keep what
  is true.
- ESLint selectors with a relative `:has(> …)` match nothing in some
  versions; the rule is silent until you see it fail.
- macOS ignores case in file names: an example that differs from a real file
  only by case shows nothing there. See that rule fail on Linux.
- Next: `tsc` on a fresh clone needs `next typegen` first (route types such
  as `LayoutProps`).
- The first `next build` rewrites `tsconfig.json`; run it once during setup
  and commit the result, or every fresh clone shows a diff.
