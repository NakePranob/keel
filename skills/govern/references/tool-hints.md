# Tool hints

Starting points, not instructions. Tools change: read the current docs and
`--version` before writing any config, and record what you checked in a
comment beside the check. Written 2026-11; the bullets below come from eval
runs on 2026-11-14.

| Rule | Go | TS / Next | Python / Django | Kotlin / Android | Swift / iOS |
|---|---|---|---|---|---|
| unit imports, layer direction | `internal/`, depguard, go-arch-lint | eslint-plugin-boundaries, dependency-cruiser, TS project references | import-linter, Tach | Gradle modules, Konsist, ArchUnit | SPM targets |
| forbidden calls | forbidigo | `no-restricted-imports` / `-syntax` | ruff `banned-api` | detekt `ForbiddenMethodCall` | SwiftLint custom rule |
| files outside known places | short test | boundaries `no-unknown-files` | short test | Konsist | short test |
| code / name formats | short test | `no-restricted-syntax` | short test | Konsist | short test |
| table ownership, tenant filter | short test, DB schemas + grants, RLS | short test | short test | short test | — |
| migration pairs | short test (Django and Atlas make it moot) | short test | moot | short test | — |
| the model unit builds and tests | `go build`/`go test` | `tsc`, test runner | `manage.py check`, pytest | `gradle check` | `swift build`/`xcodebuild test` |

semgrep covers most rows in every language, but it is a new tool: use it only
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
