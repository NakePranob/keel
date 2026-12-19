# Brownfield Quarantine (Chaotic Legacy Repos)

Read this only when a repo has no consistent unit shape, tangled BE/FE folders,
missing tests, or checks that are already red. Clean or mildly drifting repos
do not need this file.

## 1. Quarantine instead of guessing a model unit

When existing code cannot be summarized as one clean unit pattern, do **not**
pick a messy unit to copy and do **not** rewrite the repo up front:

1. Ask the owner to confirm a **clean zone** folder for new code (this narrows
   `govern`'s "never create a directory the project does not have" rule, only
   on the owner's explicit yes) and mark existing tangled areas as
   **`Legacy (frozen)`** in `AGENTS.md` `## Structure`.
2. Add two boundary rules to stop the mess from spreading:
   - **`no-new-legacy-files`** — fail when a diff adds a file inside a
     `Legacy (frozen)` folder (except bug fixes in existing files).
   - **`legacy-boundary`** — constrain import direction between clean code,
     legacy code, and BE↔FE layers, using the tool's baseline allowlist for
     existing violations so only **new** crossings fail.
3. Explicitly note **`do NOT copy legacy`** on the `Copy a new one from:` line
   in `AGENTS.md` until a clean unit exists.

## 2. Scoped Green Baseline (for `See it fail`)

When the repo already has hundreds of type/lint errors or no test runner:

- Scope the new check command (e.g. a dedicated `tsconfig`, linter glob, or
  baseline flag) to the **clean zone + changed files** so CI starts **green on
  Day 1**.
- Run `See it fail` (`checks.md`) inside that green scope. Do not wait for the
  entire legacy repo to go green before protecting new code.

## 3. First Real Feature = Model Unit

Avoid wiring a fake dummy unit into a messy production app. Instead:

1. Record the target unit shape in an ADR (or `AGENTS.md` Structure).
2. Build the **next real feature** in the clean zone using `build-unit` (with
   tests and review).
3. Promote that first real, reviewed feature to `Copy a new one from:`.
4. Migrate legacy code opportunistically in vertical slices via `refactor` when
   those areas are touched.
