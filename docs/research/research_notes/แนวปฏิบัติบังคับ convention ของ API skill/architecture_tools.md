# Architecture-conformance tooling across languages: rule models, baselines, DI, and self-testing

Research date: 2026-11-11. Versions noted where a primary page showed one. Where a page did not show a fact, it is in Gaps, or under Inferences and marked "unverified" when it comes from background knowledge rather than a page fetched for these notes.

## Q1. Rule model per tool: what each one models, and how a "layer" is identified

### Takeaway
Every tool builds on the same three ideas: a named group of code (module, component, layer, element, tag), a directed allow or deny edge between groups, and sometimes a public surface (barrel, interface, named interface, API package). They differ in how a file is assigned to a group: by path glob or regex (dependency-cruiser, eslint-plugin-boundaries, go-arch-lint, depguard, Tach), by package name (ArchUnit, Konsist, NetArchTest, import-linter, Spring Modulith), by project tag (Nx, Sheriff), or by folder plus a manifest (Packwerk). They also differ in whether an indirect (transitive) import counts. import-linter counts it by default; most of the others check only direct imports.

### Cited Findings

**ArchUnit (Java), 1.5.1 per the user guide**
- Layers are declared as `layeredArchitecture().layer("Name").definedBy("<package identifier>")`, so a layer is a package pattern. The rules are `whereLayer(...).mayNotBeAccessedByAnyLayer()` and `mayOnlyBeAccessedByLayers(...)`, which makes this an allowlist of who may call in — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- `onionArchitecture()` takes `domainModels`, `domainServices`, `applicationServices` and `adapter(name, package)`. Adapters may not depend on each other, and the core may not depend on adapters — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- Slices are `slices().matching("..(*)..")`, where the capture group names the slice. The assertions are `beFreeOfCycles()` and `notDependOnEachOther()`. `assignedFrom(SliceAssignment)` lets custom code assign a class to a slice — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- A PlantUML component diagram can serve as the rule: `adhereToPlantUmlDiagram`, where each component's stereotype is a package identifier and the arrows are the allowed dependencies. Its options are `consideringAllDependencies`, `consideringOnlyDependenciesInDiagram` and `consideringOnlyDependenciesInAnyPackage` — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)

**ArchUnitTS (TypeScript)**
- The API works on files: `projectFiles().inFolder('src/presentation/**').shouldNot().dependOnFiles().inFolder('src/database/**')`, plus `haveNoCycles()`. Files are selected with `withName('*-service.ts')`, `inPath` and `inFolder`, using globs or regexes. A layer can therefore be a folder or a filename suffix — [ArchUnitTS README](https://github.com/LukasNiessen/ArchUnitTS)
- Also offers `projectSlices().definedBy(...).should().adhereToDiagram(diagram)` with PlantUML, `nxProjectSlices()` for Nx, custom predicates through `adhereTo(...)`, and metrics such as LCOM, instability and distance from the main sequence — [ArchUnitTS README](https://github.com/LukasNiessen/ArchUnitTS)
- Version 2.5.0 is dated 2026-09-12 in the README, which compares it with ts-arch. In the README's table, ts-arch has cycles, layers, UML and slicing but is Jest-only — [ArchUnitTS README](https://github.com/LukasNiessen/ArchUnitTS)

**dependency-cruiser (JS/TS)**
- The config has `forbidden` rules (one message per broken rule), `allowed` rules (anything that matches none is reported as `not-in-allowed`, with severity `allowedSeverity`, default `warn`) and `required` rules (a `module` must depend on something, and `reachable` makes that transitive). It supports denylist, allowlist and required-edge modes side by side — [rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md)
- Rules are `from` and `to` with `path` and `pathNot`, which are regexes, not globs. Capture groups in `from.path` can be referenced as `$1` in `to.path`. This is how "a module may only import its own sibling" is written without one rule per module — [rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md)
- Transitive conditions include `reachable` (dead code, or transient dependencies), `circular` with `via` and `viaOnly`, `orphan`, `ancestor`, `moreUnstable` (instability), and `numberOfDependentsLessThan` / `MoreThan`. Edges can be filtered by `dependencyTypes` (`npm`, `npm-dev`, `core`, `local`, `type-only`, ...), `dynamic` and `preCompilationOnly`. `scope: folder` exists since 11.7.0 — [rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md)
- `extends` merges configs. Named rules merge by name, with the local file winning, and `allowed` rules are concatenated — [rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md)

**eslint-plugin-boundaries (JS/TS), 7.4.1 per its docs site**
- Elements are declared in `boundaries/elements` as `{ type, pattern, capture }` with path globs. Separately, `boundaries/files` assigns `{ pattern, category }`, for example `**/*.spec.js` → `test`. A file can be in several categories, so a filename suffix works as a second classifier alongside the folder — [eslint-plugin-boundaries README](https://github.com/javierbrea/eslint-plugin-boundaries)
- The one main rule is `boundaries/dependencies`. Its `default` is `allow` or `disallow`, and if omitted, dependencies that match no policy are disallowed. `rules` are policies with `from`, `to`, `allow`, `disallow` and `message`; the last matching policy wins, and inside a policy `disallow` is evaluated before `allow`. `dependency.kind` is `value`, `type` or `typeof` and replaces the deprecated `importKind` — [jsboundaries.dev dependencies rule](https://www.jsboundaries.dev/docs/rules/dependencies/)
- Captures can be templated, for example `{{ from.element.captured.family }}`, together with array queries (`anyOf`, `noneOf`, `allOf`, ...) and `expand`. `boundaries/external` and `entry-point` are deprecated: use `checkAllOrigins: true` with the `module` selector instead — [jsboundaries.dev dependencies rule](https://www.jsboundaries.dev/docs/rules/dependencies/)

**Nx enforce-module-boundaries**
- Projects carry tags, and `depConstraints` pair a `sourceTag` with `onlyDependOnLibsWithTags`. A tag can be `*` (any project, including untagged ones), an exact string, a regex such as `/^scope.*/`, or a glob with basic `*`. An untagged project cannot depend on anything unless all tags are allowed — [Nx docs](https://nx.dev/docs/features/enforce-module-boundaries)
- There are two engines: the ESLint/Oxlint rule (JS/TS imports and package.json) and `@nx/conformance/enforce-project-boundaries` (the Nx graph, any language, Enterprise plan only), which uses `onlyDependOnProjectsWithTags` — [Nx docs](https://nx.dev/docs/features/enforce-module-boundaries)
- `notDependOnLibsWithTags` is a per-constraint denylist. `banTransitiveDependencies` concerns undeclared transitive npm packages, not project tags — [Nx search results / tessl mirror of the @nx/eslint-plugin docs](https://tessl.io/registry/tessl/npm-nx--eslint-plugin/21.4.0/files/docs/module-boundaries.md)

**Sheriff (TS)**
- A module is a folder with an `index.ts` that acts as its public API. Tags are applied automatically or by hand, and dependency rules work on tags. It runs through `@softarc/eslint-plugin-sheriff` or a standalone CLI (`init`, `verify`, `list`, export) — [Sheriff README](https://github.com/softarc-consulting/sheriff)

**import-linter (Python)**
- Contract types are `forbidden`, `protected` (no direct import except from an allowlist), `layers`, `independence`, `acyclic siblings`, and custom — [import-linter contract types](https://import-linter.readthedocs.io/en/stable/contract_types/)
- In a layers contract, layers are listed top to bottom as module names relative to `containers`. `|` marks independent siblings, `:` marks siblings that may import each other, and parentheses mark an optional layer. `exhaustive` requires every module in a container to be declared as a layer. Indirect imports are checked ("chains of imports via other modules") — [layers contract](https://import-linter.readthedocs.io/en/stable/contract_types/layers/)
- The forbidden contract has `source_modules` and `forbidden_modules`, which may be top-level external packages when `include_external_packages = True`. Indirect imports are checked by default, and `allow_indirect_imports` turns that off. `as_packages` defaults to True, so descendants are included — [forbidden contract](https://import-linter.readthedocs.io/en/stable/contract_types/forbidden/)
- Wildcards: `*` matches one module name and `**` matches any depth. A wildcard must replace a whole name — [import-linter contract types](https://import-linter.readthedocs.io/en/stable/contract_types/)

**Tach (Python), gauge.sh**
- `[[modules]]` entries have `path` (an import path; globs allowed, more specific wins), `depends_on` (allowlist; if omitted, any module is allowed), `cannot_depend_on` (denylist, which takes precedence), `layer`, `visibility` (who may import this module), `utility` (importable without being declared) and `unchecked` — [Tach configuration](https://docs.gauge.sh/usage/configuration)
- `layers` is an ordered list, first entry highest. `layers_explicit_depends_on` makes crossing layers need a `depends_on`. Top-level settings are `exact` (unused declared deps fail), `forbid_circular_dependencies` and `root_module` (`ignore`, `allow`, `dependenciesonly` or `forbid`) — [Tach configuration](https://docs.gauge.sh/usage/configuration)
- `[[interfaces]]` have `expose` (regex), `from`, `visibility` and `exclusive`. Importing a name that is not exposed fails with "Module 'core' has a public interface..." — [Tach interfaces](https://docs.gauge.sh/usage/interfaces)
- `tach.domain.toml` files sit next to the code so each team owns its own module definitions. `//` references paths outside the domain — [Tach configuration](https://docs.gauge.sh/usage/configuration)

**go-arch-lint (Go)**
- The `.go-arch-lint.yml` schema is `version: 3` (latest). It has `workdir`, `components` (named groups with `in:` globs, where `*` is one level and `**` is many), `commonComponents` (importable by anyone), `vendors` and `commonVendors`, and `deps.<component>` with `mayDependOn` (components), `canUse` (vendors), `anyProjectDeps` (suggested for DI/main components), `anyVendorDeps` and a per-component `deepScan`. `allow.depOnAnyVendor`, `allow.deepScan` (default true since v3) and `ignoreNotFoundComponents` complete the global options — [go-arch-lint syntax](https://github.com/fe3dback/go-arch-lint/blob/master/docs/syntax/README.md)
- The model is allowlist only. The CLI has `check` (exit code 1 on warnings, `--max-warnings` default 512, `--json`) and `graph`. Building from source needs Go 1.25+ — [go-arch-lint README](https://github.com/fe3dback/go-arch-lint)

**depguard (Go, run through golangci-lint)**
- The v2 model is a map of named `rules`. Each rule has `list-mode` (`original`, `strict` or `lax`), `files` (globs, with `$all`, `$test` and `!` negation), `allow` (a list) and `deny` (a list of `{pkg, desc}`). Entries match by prefix unless they end in `$` (exact match), and `$gostd` means the standard library. With no rules defined, only `$gostd` is allowed — [golangci-lint linter settings](https://golangci-lint.run/docs/linters/configuration/)
- In `strict` mode an import must be on the allow list, unless a deny entry is a longer (more specific) match. In `lax` mode anything not denied passes, unless a longer allow entry matches. Most specific wins — [golangci-lint linter settings](https://golangci-lint.run/docs/linters/configuration/)
- It works per file and per import path, with no notion of a component, so a layer is "files matching a glob" — [golangci-lint linter settings](https://golangci-lint.run/docs/linters/configuration/)

**Packwerk (Ruby, Shopify)**
- A package is a folder with a `package.yml` holding `enforce_dependencies: true|strict` and `dependencies: [components/platform, ...]`, which is an allowlist. `packwerk validate` also checks that the package graph is acyclic — [Packwerk USAGE](https://github.com/Shopify/packwerk/blob/main/USAGE.md)
- It checks static constant references in Zeitwerk-autoloaded code, not `require`. Method calls and objects passed around are ignored, though Sorbet signatures expose parameter types. It is designed to avoid false positives and accepts false negatives. The public-API (privacy) checker moved to `packwerk-extensions` — [Packwerk README](https://github.com/Shopify/packwerk)

**Spring Modulith, 2.1.1 stable (2.2.0-M2 preview)**
- By default a module is a direct sub-package of the `@SpringBootApplication` package. The module's base package is its API and sub-packages are internal. Alternatives are `spring.modulith.detection-strategy=explicitly-annotated` (`@ApplicationModule` or jMolecules `@Module`) or a custom `ApplicationModuleDetectionStrategy`. Nested modules exist since 1.3 — [Spring Modulith Fundamentals](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- Named interfaces come from `@NamedInterface("spi")` on `package-info.java`, or on a `@PackageInfo` type in Kotlin. `@ApplicationModule(allowedDependencies = "order :: spi")` or `"order :: *"` is the allowlist. `Type.OPEN` exposes a module's internals and is meant for legacy code — [Spring Modulith Fundamentals](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- `ApplicationModules.of(App.class).verify()` checks for no cycles, no references into internal packages, and allowed dependencies if declared. It also runs jMolecules ArchUnit rules when they are on the classpath. `detectViolations().filter(...).throwIfPresent()` filters violations, and `VerificationOptions.withAdditionalVerifications(...)` adds checks — [Spring Modulith Verification](https://docs.spring.io/spring-modulith/reference/verification.html)

**NetArchTest (.NET)**
- Fluent API: `Types.InCurrentDomain()` or `InAssembly(...)`, then `.That().ResideInNamespace(...)`, `.Should()` or `.ShouldNot().HaveDependencyOn(...)`, then `.GetResult().IsSuccessful`, which also lists the failing types. `ICustomRule` with `MeetCustomRule()` adds custom rules. It is built on Mono.Cecil and targets .NET Standard 2.0. The page shows no version or date — [NetArchTest README](https://github.com/BenMorris/NetArchTest)

**ArchUnitNET (.NET)**
- A .NET port of ArchUnit. The NuGet page shows an alpha line (2.4.0-alpha.x) that mentions JSON configuration and baselines — [NuGet ArchUnitNET](https://www.nuget.org/packages/ArchUnitNET/). This was not checked against the repo; see Gaps.

**Konsist (Kotlin)**
- `Konsist.scopeFromProject()` or `scopeFromProduction()`, then declaration queries such as `.classes().withNameEndingWith("UseCase").assertTrue { it.resideInPackage("..usecase..") }`, plus `assertArchitecture { Layer("Domain", "com.myapp.domain..") ... dependsOnNothing() / dependsOn(domain) }`. Rules are written as JUnit or Kotest tests. The README's snippet shows version `1.0.0-beta.1` — [Konsist README](https://github.com/LemonAppDev/konsist)

### Inferences
- There are four ways to identify a layer. Path glob or regex: dependency-cruiser, eslint-plugin-boundaries elements, go-arch-lint `in:`, depguard `files`, ArchUnitTS `inFolder`. Filename suffix: eslint-plugin-boundaries `files` categories, ArchUnitTS `withName('*.controller.ts')`, Konsist `withNameEndingWith`. Package or namespace: ArchUnit, import-linter, Spring Modulith, NetArchTest. Tag on a project: Nx, Sheriff. Only ArchUnit, Konsist and NetArchTest, which see bytecode or AST declarations, could also use an annotation as the layer key. ArchUnit's `resideIn...`/`annotatedWith` predicates do this; that is unverified in these notes.
- Allowlist versus denylist: Packwerk, go-arch-lint, Spring Modulith `allowedDependencies`, Nx `onlyDependOnLibsWithTags`, Tach `depends_on` and ArchUnit `mayOnlyBeAccessedByLayers` default to allowlists. Denylists appear as dependency-cruiser `forbidden`, import-linter `forbidden`, Tach `cannot_depend_on`, Nx `notDependOnLibsWithTags` and depguard `deny`. A neutral config should express both, with "most specific wins" (depguard) or "last match wins" (eslint-plugin-boundaries) as an explicit tie-break.
- Direct versus transitive: import-linter is the outlier because it checks indirect chains by default. dependency-cruiser does so only with `reachable` or `circular`. The rest look at direct edges only. A neutral config needs a per-rule `transitive: bool`, and a compiler should refuse to emit `transitive: true` for a backend that cannot honour it rather than drop it silently.
- Public API surfaces: Sheriff `index.ts`, Spring Modulith base package plus `@NamedInterface`, Tach `[[interfaces]] expose`, import-linter `protected`, packwerk-extensions privacy and Nx deep-import checks. ArchUnit has no first-class concept for it. You express it as "classes in `..internal..` may only be accessed by the same slice".

### Gaps
- Sheriff's detailed config keys (`modules` mapping with `<domain>` placeholders, `depRules`, `root`, `noTag`, `enableBarrelLess`): the docs URL returned 404, and only the README was read.
- Whether Nx's `notDependOnLibsWithTags` checks transitive project dependencies: no primary page confirmed it either way.
- Whether Tach checks only direct imports: not stated on the pages read.
- eslint-plugin-boundaries element `mode` (`file`, `folder`, `full`) and `basePattern`: these are documented on a separate "Classification" page that was not read.
- ArchUnitNET's freeze and baseline API, and NetArchTest's current version or whether it is still maintained: not confirmed.

## Q2. Exceptions for existing violations: baselines, freeze files, inline ignores

### Takeaway
There are three granularities. A per-violation identity store is the most precise: ArchUnit FreezingArchRule (line numbers ignored), Packwerk `package_todo.yml` (per package → constant → violation type → file) and dependency-cruiser `--baseline` (a JSON of known violations). A per-file-per-rule count is the coarsest: ESLint bulk suppressions. Per-edge config entries sit in the config itself: import-linter `ignore_imports`, which errors on unmatched entries by default. Tach has inline `tach-ignore` directives with optional mandatory reasons. go-arch-lint has no baseline.

### Cited Findings
- **ArchUnit FreezingArchRule.** `FreezingArchRule.freeze(rule)` records existing violations in a `ViolationStore` (plain text files by default, meant to be committed). Later runs report only new violations, and fixed ones are removed from the store, so it shrinks on its own. Line numbers are ignored by default, so a violation that moves stays matched. The properties are `freeze.store.default.path`, `allowStoreCreation` (default false, so CI cannot create a store), `allowStoreUpdate` (default true) and `freeze.refreeze`. A custom `ViolationStore` or `ViolationLineMatcher` can be plugged in — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- **ArchUnit `archunit_ignore_patterns.txt`.** Regexes matched against violation messages, placed at the classpath root, that suppress matching violations — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- **Freeze-store churn in practice.** In a Checkstyle PR, one added violation produced a store diff removing more than 1,000 lines — [checkstyle PR #12190 via search](https://github-redirect.dependabot.com/checkstyle/checkstyle/pull/12190). Apache Flink's workflow for accepting a new violation is to set refreeze, rerun, then revert the flag — [Flink architecture tests README](https://apache.googlesource.com/flink/+show/refs/heads/master/flink-architecture-tests/README.md)
- **Packwerk `package_todo.yml`.** Keyed by package, then constant, then violation type, then the list of files, which is per-file and per-constant granularity. `packwerk update-todo` records violations and removes resolved ones, and the docs call it a last resort. `enforce_dependencies: strict` makes `check` fail on any new violation and makes `update-todo` refuse to add new ones. `check` reports both new and stale entries — [Packwerk USAGE](https://github.com/Shopify/packwerk/blob/main/USAGE.md)
- **dependency-cruiser.** `dependency-cruiser src --baseline [file]` writes `.dependency-cruiser-known-violations.json` and prints new, same and stale counts, ignoring severity in the comparison. `--ignore-known` lowers the severity of known violations to `ignore`, and the `err` reporter prints "⚠ N known violations ignored". `depcruise-baseline` is deprecated in favour of `--baseline` — [dependency-cruiser CLI](https://github.com/sverweij/dependency-cruiser/blob/main/doc/cli.md)
- **ESLint bulk suppressions** were introduced in ESLint v9.24.0 (blog post 2025-04-04). They live in `eslint-suppressions.json` at the project root, which can be moved with `--suppressions-location`, and are created with `--suppress-all` or `--suppress-rule <name>`. The file stores a count per file per rule, not line numbers. If the count goes up, ESLint reports every violation of that rule in that file, because it cannot tell which ones are new. Stale entries produce a warning, and `--prune-suppressions` removes them — [ESLint blog: Introducing bulk suppressions](https://eslint.org/blog/2025/04/introducing-bulk-suppressions/); [ESLint v9.24.0 release](https://eslint.org/blog/2025/04/eslint-v9.24.0-released/)
- The original bulk suppressions draft exited with code 2 on unused suppressions. That was relaxed after users asked to be able to ignore unpruned entries — [search summary of ESLint docs/blog](https://eslint.org/docs/head/use/suppressions)
- The search result headline says ESLint v9.x reached end of life on 2026-08-06 — [ESLint v9.28.0 post banner](https://eslint.org/blog/2025/05/eslint-v9.28.0-released/)
- A separate, older mechanism also exists: `@rushstack/eslint-bulk` with `.eslint-bulk-suppressions.json` — [npm @rushstack/eslint-bulk](https://www.npmjs.com/package/@rushstack/eslint-bulk)
- **import-linter `ignore_imports`.** A list of `importer -> imported` entries with `*` and `**` wildcards, set per contract. `unmatched_ignore_imports_alerting` defaults to `error`, so an ignore entry that no longer matches fails the build — [import-linter contract types](https://import-linter.readthedocs.io/en/stable/contract_types/)
- **Tach.** Inline `tach-ignore` directives. The rule `unused_ignore_directives` defaults to `warn`, and `require_ignore_directive_reasons` defaults to `off`. `unchecked = true` on a module opts it out entirely — [Tach configuration](https://docs.gauge.sh/usage/configuration)
- **go-arch-lint** has no dedicated baseline. The README's adoption advice is to record existing violations in the config and mark them `todo`. The closest settings are `exclude`, `excludeFiles` and `ignoreNotFoundComponents` — [go-arch-lint README](https://github.com/fe3dback/go-arch-lint); [syntax](https://github.com/fe3dback/go-arch-lint/blob/master/docs/syntax/README.md)
- **Spring Modulith** has no store. `detectViolations().filter(...)` lets you drop known violations in code, and `Type.OPEN` is the migration escape hatch — [Spring Modulith Verification](https://docs.spring.io/spring-modulith/reference/verification.html); [Fundamentals](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- **Elixir ArchTest.Freeze**, as a cross-check of the pattern: one violation per line in a text file, and deleting the file unfreezes the rule — [hexdocs ArchTest.Freeze](https://hexdocs.pm/arch_test/ArchTest.Freeze.html)

### Inferences
- A neutral baseline format that can compile to the precise backends should key each violation by (rule id, from-unit, to-unit or symbol, kind), with no line numbers. That is the intersection of the ArchUnit, Packwerk, dependency-cruiser and import-linter models. It can be lowered to ESLint's per-file-per-rule count when that backend is the target, losing precision.
- The best practice the tools share is ratcheting. Fixed violations leave the baseline automatically or are flagged as stale (ArchUnit auto-shrinks; Packwerk, dependency-cruiser and ESLint report stale entries; import-linter errors on unmatched ignores). New entries are blocked in CI (ArchUnit `allowStoreCreation=false`, Packwerk `strict`). A generated config should default to "unmatched exception = error", as import-linter does.
- Inline per-line directives (`tach-ignore`, `// eslint-disable-next-line`) are the most local form, but they are scattered and hard to audit. Requiring a reason, as Tach can, is worth copying.

### Gaps
- Whether `go-arch-lint` v4 (if it exists) adds a baseline: no v4 schema was found; the syntax doc says 3 is the latest.
- The exact JSON shape of dependency-cruiser's known-violations file (it is a list of violations that each carry `rule.name`, `from` and `to`, or cycle data). That shape is unverified because the CLI page did not show it.
- ArchUnitNET baseline semantics.

## Q3. Framework DI where the dependency is not a plain import

### Takeaway
None of the import-graph tools see container wiring that is configured by strings or reflection. What saves most cases is that typed DI still leaves a type reference in source: a constructor parameter type in Spring, NestJS or Go, or a Sorbet signature in Ruby. Spring Modulith is the only tool that treats injection as a dependency on purpose, at bytecode level. The usual workaround elsewhere is to exempt the composition root, for example go-arch-lint's `anyProjectDeps` for DI/main components.

### Cited Findings
- Spring Modulith analyses at the type level through ArchUnit and treats a reference into another module's internal package as a violation, wherever it comes from — [Spring Modulith Verification](https://docs.spring.io/spring-modulith/reference/verification.html). Module detection is package-based, and Spring beans live in those packages — [Fundamentals](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- Packwerk ignores method calls and objects passed around at runtime, and sees only static constant references. Sorbet signatures make parameter types visible — [Packwerk README](https://github.com/Shopify/packwerk)
- go-arch-lint suggests `anyProjectDeps: true` for DI/main components, that is, the composition root is whitelisted. `deepScan` (on by default in v3) enables "advanced AST analysis" — [go-arch-lint syntax](https://github.com/fe3dback/go-arch-lint/blob/master/docs/syntax/README.md)
- Tach skips `TYPE_CHECKING`-guarded imports by default (`ignore_type_checking_imports = true`) — [Tach configuration](https://docs.gauge.sh/usage/configuration)
- dependency-cruiser and eslint-plugin-boundaries can tell type-only edges from value edges (`dependencyTypes: type-only`, `preCompilationOnly`, `dependency.kind: type|value|typeof`). That decides whether an interface-only import used for DI counts — [dependency-cruiser rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md); [jsboundaries.dev](https://www.jsboundaries.dev/docs/rules/dependencies/)

### Inferences (unverified, not on pages read)
- **NestJS.** `@Module({ imports: [OtherModule] })` and constructor-injected providers are ordinary TS imports of class tokens, so import-graph tools see them. String or symbol injection tokens (`@Inject('TOKEN')`) and `forwardRef` hide the edge. None of the JS tools above parse `@Module` metadata.
- **Django.** `INSTALLED_APPS` strings, `settings.AUTH_USER_MODEL`, string foreign keys (`'app.Model'`), signals and `apps.get_model` are invisible to import-linter and Tach, which follow `import` statements only. A neutral config should flag string-wired frameworks as a known false-negative class, the way Packwerk openly accepts false negatives.
- **Go.** Wire, fx or manual constructor injection uses interface types. If the interface sits in the consumer package (the Go idiom), the import edge runs from the composition root only, so `anyProjectDeps` on the root plus allowlists everywhere else captures the intent.
- **Design rule for the neutral config.** Model a first-class `composition_root` (or `wiring`) unit that is exempt from the outbound allowlist. Optionally, emit per-framework extra checks: Spring Modulith `verify()` for Spring, and a custom ArchUnit or ESLint rule over decorator metadata for NestJS.

### Gaps
- No primary source found on NestJS-aware boundary checking (for example an ESLint rule reading `@Module` metadata) or on Django-app-aware import-linter contracts.
- Spring Modulith's dependency-type classification (DEFAULT, USES_COMPONENT, ENTITY, EVENT_LISTENER) was not on the pages read.
- Whether go-arch-lint `deepScan` resolves method calls on injected interfaces back to the implementation's component: the syntax doc does not say.

## Q4. How rules are shown to actually catch violations ("test the test")

### Takeaway
The only built-in safeguard is the "empty should fails" guard, in ArchUnit and ArchUnitTS: a rule that matches zero classes or files fails, which catches renamed paths that would otherwise pass in silence. Beyond that, practitioners hand-plant a violating file and watch the rule fail. There is a growing literature on mutation and metamorphic testing of static analysers (µSE/MASC, Slither, StaAgent), but none of it targets architecture-conformance rules specifically. Combining the two ideas is an open area.

### Cited Findings
- ArchUnit fails a rule by default if its `should` part is evaluated against an empty set of classes, "after a package rename" for instance. It can be overridden with `allowEmptyShould(true)` or `archRule.failOnEmptyShould=false`. The user guide describes no other way to test that a rule detects violations — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- ArchUnitTS: a rule that matches zero files fails by default (`allowEmptyTests: false`), so a typo in a folder path cannot give a false pass. Since 2.5.0 (2026-09-12), a missing or invalid referenced tsconfig throws `TechnicalError` instead of being skipped in silence. `await rule.check()` returns the violations array for direct assertions — [ArchUnitTS README](https://github.com/LukasNiessen/ArchUnitTS)
- import-linter errors on `ignore_imports` entries that match nothing (a stale exception), and its layers `exhaustive` option fails when a module is not assigned to any layer — [contract types](https://import-linter.readthedocs.io/en/stable/contract_types/); [layers](https://import-linter.readthedocs.io/en/stable/contract_types/layers/)
- go-arch-lint fails by default when a component's `in:` matches nothing (`ignoreNotFoundComponents: false`) — [go-arch-lint syntax](https://github.com/fe3dback/go-arch-lint/blob/master/docs/syntax/README.md)
- Tach `exact = true` fails when a declared dependency is unused, which catches stale allowlists — [Tach configuration](https://docs.gauge.sh/usage/configuration)
- Practitioner pattern: tutorials add a deliberately violating class, such as a Util using CustomerService or a service injected into a repository, and confirm that the ArchUnit test goes red — [reflectoring.io](https://reflectoring.io/enforce-architecture-with-arch-unit); [jdriven blog](https://blog.jdriven.com/2018/10/testing-the-architecture-archunit-in-practice)
- ArchUnitNET rules can be evaluated and their results read directly, which makes a "known-bad fixture yields violation X" assertion possible — [Milan Jovanović, ArchUnitNET fitness functions](https://milanjovanovic.tech/blog/architecture-fitness-functions-archunitnet)
- **Literature on mutation testing of static analysers**
  - µSE (Bonett et al.) mutates Android apps to find soundness flaws in security static analysers — [arXiv 1806.09761](https://arxiv.org/pdf/1806.09761). The follow-up evaluates crypto-API misuse detectors at 20,303 mutants against nine detectors — [arXiv 2102.06829](https://arxiv.org/pdf/2102.06829)
  - Trail of Bits inject bugs through mutants and check whether Slither detects them, then use the misses to write new rules — [Trail of Bits: Using mutants to improve Slither](https://blog.trailofbits.com/2022/08/17/using-mutants-to-improve-slither/)
  - StaAgent uses LLM-generated, semantically equivalent mutants to test SpotBugs, SonarQube, ErrorProne, Infer and PMD rules through metamorphic testing — [arXiv 2507.15892](https://arxiv.org/html/2507.15892v1)
  - An empirical study of false negatives and false positives in PMD, SonarQube and SpotBugs uses mutation operators derived from historical issues — [arXiv 2408.13855](https://arxiv.org/pdf/2408.13855)
  - A 2026 preprint mutates a verifier's own refusal sites, so what gets tested is the checker's gatekeeping code — [arXiv 2608.26183](https://arxiv.org/pdf/2608.26183)

### Inferences
- A practical "test the test" scheme for a generated rule config has three steps. (1) Ship a fixture tree with one deliberate violation per rule, and assert that each backend reports exactly the expected rule id against that file; ESLint plugins already do this with `RuleTester` valid and invalid cases (unverified here). (2) Assert the negative: the clean fixture passes. (3) Run a mutation step that rewrites a real import into a forbidden edge for each declared rule (rule-directed mutants) and requires every mutant to be killed. Mutants that survive mean the rule is dead or the backend dropped it.
- The empty-match guard (ArchUnit, ArchUnitTS, go-arch-lint `ignoreNotFoundComponents=false`, import-linter `exhaustive`) is cheap and should be on by default in every compiled backend: every declared unit must match at least one file.
- When one neutral config compiles to several backends, a cross-backend differential test (same fixture, every backend, same violation set) is the metamorphic-testing analogue of StaAgent. It catches lossy compilation, for example transitive semantics or type-only edges that one backend cannot express.

### Gaps
- No paper found on mutation testing of architecture-conformance rules (ArchUnit-style) specifically. The literature found targets security, bug-finding and smart-contract analysers.
- How each tool's own repo tests its rules (ArchUnit's own test suite layout, import-linter's fixture packages, eslint-plugin-boundaries tests) was not inspected. The eslint-plugin-boundaries README lists `test/` but does not describe it.

## Q5. Which tools can be driven from a generated config (config as code)

### Takeaway
Configs that are code can read another file: dependency-cruiser (JS config since 4.7.0), every ESLint plugin through flat config (eslint-plugin-boundaries, Nx, Sheriff's ESLint plugin), `sheriff.config.ts`, and the test-framework tools (ArchUnit, ArchUnitTS, Konsist, NetArchTest, ArchUnitNET, Spring Modulith verify options). Static-file tools need the neutral config compiled into their format: import-linter (TOML or INI), Tach (`tach.toml` / `tach.domain.toml`), go-arch-lint (YAML), depguard (golangci YAML), Packwerk (`package.yml` per folder), and Spring Modulith's package-info annotations.

### Cited Findings
- dependency-cruiser accepts JavaScript configs "from version 4.7.0", and `extends` merges configs, so a JS config can load and translate a neutral file at run time. A config file is picked up by default from v13 — [rules-reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md); [CLI](https://github.com/sverweij/dependency-cruiser/blob/main/doc/cli.md)
- Sheriff is configured through `sheriff.config.ts`, generated by `npx sheriff init`, and enforced through an ESLint plugin or CLI — [Sheriff README](https://github.com/softarc-consulting/sheriff)
- ArchUnitTS rules are TS code inside Jest, Vitest, Jasmine or Mocha tests, with `rule.check()` returning violations — [ArchUnitTS README](https://github.com/LukasNiessen/ArchUnitTS). Konsist rules are JUnit or Kotest tests — [Konsist README](https://github.com/LemonAppDev/konsist). ArchUnit rules are Java, and the PlantUML diagram option means a generated `.puml` file can be the rule — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- Spring Modulith allows `allowedDependencies` in `package-info.java` annotations (static), plus programmatic `VerificationOptions` and `detectViolations().filter(...)` (code) — [Fundamentals](https://docs.spring.io/spring-modulith/reference/fundamentals.html); [Verification](https://docs.spring.io/spring-modulith/reference/verification.html)
- Static formats: go-arch-lint reads `.go-arch-lint.yml` (`--arch-file` to override) — [go-arch-lint README](https://github.com/fe3dback/go-arch-lint). depguard rules live under golangci-lint's `linters.settings.depguard.rules` — [golangci-lint](https://golangci-lint.run/docs/linters/configuration/). Tach uses `tach.toml` plus distributed `tach.domain.toml` — [Tach configuration](https://docs.gauge.sh/usage/configuration). Packwerk uses one `package.yml` and one `package_todo.yml` per package folder — [Packwerk USAGE](https://github.com/Shopify/packwerk/blob/main/USAGE.md)
- Nx tags live in each project's config and `depConstraints` in the ESLint config. The Conformance rule runs on the Nx graph for any language — [Nx docs](https://nx.dev/docs/features/enforce-module-boundaries)
- The ArchUnitNET 2.4.0-alpha NuGet listing mentions JSON configuration — [NuGet ArchUnitNET](https://www.nuget.org/packages/ArchUnitNET/). Unconfirmed.

### Inferences
- For a language-neutral rule file, the lowest-friction targets are the ones that are code (dependency-cruiser, ESLint flat config, ArchUnit, Konsist and friends), because they can `require` or parse the neutral file directly and need no generation step. For the static ones (go-arch-lint, depguard, import-linter, Tach, Packwerk), generate the files and add a CI "generated file is up to date" check, the same pattern as `openapi-bundle` or `go generate` diffs.
- Expressiveness mismatches a compiler must handle explicitly:
  - capture-group templating (dependency-cruiser `$1`, eslint-plugin-boundaries `{{captured}}`): expand to N rules for backends without it (go-arch-lint, depguard)
  - transitive checking: only import-linter natively, and dependency-cruiser via `reachable`
  - type-only edges: JS tools only
  - public-interface exposure: Tach, Sheriff, Spring Modulith and packwerk-extensions natively; elsewhere only via an "internal" sub-path deny
  - baselines: map to ArchUnit freeze, `package_todo.yml`, the dependency-cruiser baseline, ESLint suppressions or import-linter `ignore_imports`; for go-arch-lint, fall back to generated per-edge exceptions
- In Go, depguard alone cannot model components or layers (it is per-file globs against import prefixes), and go-arch-lint cannot do denylists or baselines. A Go backend therefore probably means go-arch-lint for component allowlists, plus depguard for forbidden vendor or stdlib packages, plus a custom `go/analysis` or archtest for forbidden calls.

### Gaps
- None of the tools reviewed covers "forbidden calls" (specific function or method invocations rather than imports) except the code-based ones (ArchUnit `callMethod`, Konsist and NetArchTest custom rules), and those were not verified on the pages read. In Go this would need a `forbidigo`-style linter, which was not researched here.
- No tool was found that already accepts a cross-language neutral architecture config. Nx Conformance (graph-based, any language, Enterprise plan) comes closest.
