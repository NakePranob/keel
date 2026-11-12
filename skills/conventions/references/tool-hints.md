# Tool hints

Starting points, not instructions. Tools change: read the current docs and
`--version` before writing any config, and record what you checked in the
ADR. Written 2026-11 from tool knowledge; nothing below was re-checked live.

| Rule | Go | TS / Next | Python / Django | Kotlin / Android | Swift / iOS |
|---|---|---|---|---|---|
| unit imports, layer direction | `internal/`, depguard, go-arch-lint | eslint-plugin-boundaries, dependency-cruiser, TS project references | import-linter, Tach | Gradle modules, Konsist, ArchUnit | SPM targets |
| forbidden calls | forbidigo | `no-restricted-imports` / `-syntax` | ruff `banned-api` | detekt `ForbiddenMethodCall` | SwiftLint custom rule |
| files outside known places | short test | boundaries `no-unknown-files` | short test | Konsist | short test |
| code / name formats | short test | `no-restricted-syntax` | short test | Konsist | short test |
| table ownership, tenant filter | short test, DB schemas + grants, RLS | short test | short test | short test | — |
| migration pairs | short test (Django and Atlas make it moot) | short test | moot | short test | — |
| templates build and test | `go build`/`go test` | `tsc`, test runner | `manage.py check`, pytest | `gradle check` | `swift build`/`xcodebuild test` |

semgrep covers most rows in every language, but it is a new tool: use it only
when the project already runs it.
