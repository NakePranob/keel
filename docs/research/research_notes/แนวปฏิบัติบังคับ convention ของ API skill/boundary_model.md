# Language-neutral model of module boundaries and architecture rules (prior art, as of 2026-11)

Research date: 2026-11-11. Version and date are given wherever the source shows one; "undated" means the page carries no date.

## Q1. Is there prior art for one boundary description that several languages or tools enforce?

### Takeaway
No open standard defines a module/layer/interface config that compiles to several language-specific enforcers. The nearest prior art falls into three groups:
- **One config, many languages, one engine.** mille is young (0.0.x). Sonargraph is commercial and has its own DSL.
- **One config over a build graph that ignores language.** Bazel visibility; Nx tags through the project graph (Conformance, enterprise-only).
- **A model plus a hand-made mapping to code.** Reflexion models (1995) define this pattern formally; Context Mapper and jMolecules are its modern Java forms.

Every per-language tool (Tach, import-linter, Packwerk/pks, Spring Modulith, ArchUnit, go-arch-lint) has its own schema, but the schemas share the same small vocabulary (see Q2). A rules.json compiled to per-language checkers would be new work, though the concepts underneath are well established.

### Cited Findings
- **mille (Rust, v0.0.14, undated)**
  - One `mille.toml` checks Rust, Go, TypeScript, JavaScript, Python, Java, Kotlin, PHP and C. — [mille README](https://docs.rs/crate/mille/latest/source/README.md)
  - Schema:
    - `[[layers]]` with `name` and `paths` (globs).
    - `dependency_mode` = `opt-in` (uses `allow`) or `opt-out` (uses `deny`).
    - `external_mode` with `external_allow` / `external_deny` for third-party libraries.
    - Naming rules (`name_deny`, …) and `allow_call_patterns` (`callee_layer`, `allow_methods`).
    - `[ignore]` and `[severity]` sections.
    - Per-language `[resolve.go] module_name`, `[resolve.typescript] tsconfig`, etc. — [mille README](https://docs.rs/crate/mille/latest/source/README.md)
  - Pipeline: tree-sitter extracts a `RawImport` list → a per-language resolver classifies each import as stdlib, internal or external → a shared `ViolationDetector`. Only parsing and resolution are language-specific. — [mille README](https://docs.rs/crate/mille/latest/source/README.md)
  - Several early releases (0.0.6, 0.0.7, 0.0.9) are yanked on docs.rs, so the project is immature. — [mille on docs.rs](https://docs.rs/crate/mille/0.0.9)
- **Sonargraph (hello2morrow, commercial)**
  - It has an "architecture DSL": artifacts have incoming "interfaces" and outgoing "connectors", each artifact gets an implicit `default` interface and connector, and include/exclude filters restrict what an interface exposes. — [IASA: Designing a DSL to describe software architecture](https://btabok.iasaglobal.org/designing-a-dsl-to-describe-software-architecture-part-1/)
  - Language support is unverified. A third-party review lists Java, Kotlin, C#, Python 3, Go, TypeScript and C/C++ — [European Purpose](https://europeanpurpose.com/tool/sonargraph). An older vendor page lists only C#, C/C++, Java/Kotlin and Python 3 — [Sonargraph product family](https://oreil.ly/apldy). The two sources conflict.
- **Bazel visibility**
  - Visibility attaches to build targets and labels, so it applies whatever the language.
  - Values: `//visibility:public`, `//visibility:private`, `//pkg:__pkg__`, `//pkg:__subpackages__`, and named `package_group`s.
  - The default is private, and the docs advise against making `default_visibility` public. — [Bazel: Visibility](https://bazel.build/concepts/visibility)
- **Nx**
  - Projects carry tags (in `project.json` or `package.json`). `depConstraints` pairs a `sourceTag` with `onlyDependOnLibsWithTags`.
  - Tags can be matched exactly, with `*`, by regex or by glob.
  - "Projects without any tags cannot depend on any other projects."
  - The ESLint/Oxlint rule covers JS/TS only. The Conformance rule (`onlyDependOnProjectsWithTags`) checks the project graph for any project type, but needs the Nx Enterprise plan. — [Nx: Enforce module boundaries](https://nx.dev/features/enforce-module-boundaries)
- **Reflexion models (Murphy, Notkin, Sullivan, FSE 1995, DOI 10.1145/222124.222136)**
  - The engineer writes a high-level model and a declarative mapping from source entities to that model. The tool compares it with a model extracted from the code and reports:
    - **convergences:** expected edges found in the code;
    - **divergences:** edges in the code that the model does not have;
    - **absences:** expected edges missing from the code.
  - The case study covered NetBSD, about 250k lines of C. — [Murphy et al., FSE'95](https://www.cs.ubc.ca/~murphy/papers/rm/fse95.html); [RMTool](https://www.cs.ubc.ca/~murphy/software/rmtool/rms.html)
- **Context Mapper + ArchUnit**
  - Validates Java code against a CML (DDD context map) model.
  - The model is a partial spec: everything in the code must exist in the model, but not everything in the model must be implemented. — [Context Mapper: Validating the Implementation against the Model](https://contextmapper.org/docs/architecture-validation-with-archunit/)
- **Structurizr / LikeC4**
  - Both are "architecture as code" diagram DSLs (C4).
  - I found no ready-made bridge from either to a code-conformance checker such as ArchUnit. — [LikeC4 README](https://cdn.jsdelivr.net/gh/likec4/likec4@main/README.md); [Structurizr](https://www2.structurizr.com)
- **Backstage system model**
  - Entities: Domain (bounded context), System (exposes public APIs, hides internals), Component, API (visibility public/restricted/private) and Resource (databases, topics, buckets).
  - The model is a catalog only; nothing enforces it in code. — [Backstage: System Model](https://backstage.io/docs/features/software-catalog/system-model)
- **jMolecules (Java)**
  - Annotations or types name architecture roles:
    - layered: `@DomainLayer`, `@ApplicationLayer`, `@InfrastructureLayer`, `@InterfaceLayer`;
    - onion: `@DomainRing`, `@ApplicationRing`, `@InfrastructureRing`;
    - hexagonal: `@PrimaryPort`, `@SecondaryPort`, `@PrimaryAdapter`, `@SecondaryAdapter`.
  - ArchUnit and jQAssistant verify them. — [jMolecules GitHub](https://github.com/xmolecules/jmolecules)
  - jMolecules 2.0 (Nov 2025) treats these concepts as "stereotypes" that assign a role to a code element, and adds an annotation processor that generates stereotype definition files. — [Drotbohm, "jMolecules 2.0", 2025-11](https://odrotbohm.github.io/2025/11/jmolecules-2.0-stereotypical)

### Inferences
- The reflexion-model split is the right base for a cross-language rules.json:
  - a language-neutral model (modules, allowed edges);
  - a per-language mapping (path glob or package → module);
  - an extracted import graph (per-language parser).
- mille follows this split in practice: shared rules, plus per-language `[resolve.*]` sections and parsers.
- "Compile rules.json to each language's native tool" (for example Go archtest, import-linter, dependency-cruiser) is technically possible, because those tools share the concepts below. No found project does it, so expect to write the per-tool generators yourself.
- Prefer path globs as the mapping. Package names differ per language; paths do not.

### Gaps
- I could not reach the official Sonargraph DSL docs (404), so the current language list and the DSL semantics are secondary-sourced.
- I did not check whether jMolecules or xMolecules has a maintained non-JVM port.
- I did not survey deptrac (PHP), dependency-cruiser (JS) or ArchUnitNET in depth; the search returned no deptrac config details.

## Q2. Which concepts recur across mature boundary systems, and how is "use a module only through its public entry" modelled?

### Takeaway
Six concepts recur almost everywhere:
1. **module**, mapped by path or package;
2. **allowed dependencies**, an allow-list per module (sometimes also a deny-list);
3. **public interface / exports**: what outsiders may import;
4. **ordered layers**;
5. **utility/shared modules** everyone may use without declaring them;
6. **no cycles**.

Next most common:
- **visibility:** who may import me (an inbound allow-list);
- **tags:** multi-dimensional grouping;
- **baseline/todo files** for incremental adoption;
- **"unchecked"/open modules** during migration.

"Public entry" has three common forms:
- a designated sub-path or package is public and the rest is private (Spring Modulith base package or `@NamedInterface`; Packwerk `app/public`);
- an expose pattern list (Tach `[[interfaces]] expose`);
- target-level visibility (Bazel).

### Cited Findings
- **Tach `tach.toml` (docs undated)**
  - Modules:
    - `[[modules]] path` (glob allowed);
    - `depends_on` (allow-list; if omitted, the module may import any module, subject to interfaces);
    - `cannot_depend_on` (deny-list, takes precedence);
    - `layer`;
    - `visibility` (modules allowed to import this one);
    - `utility` (importable by all without declaring it);
    - `unchecked` (for incremental adoption).
  - Interfaces: `[[interfaces]] expose` (regex list of public members), `from` (which modules adopt this interface), `visibility`, `exclusive`.
  - Layers: `layers = ["ui","commands","core"]`, with the first entry the highest.
  - Other settings: `layers_explicit_depends_on`, `forbid_circular_dependencies`, `root_module = ignore|allow|dependenciesonly|forbid`.
  - Domains: `tach.domain.toml` sits beside the code for per-team ownership, with a `//` prefix for absolute paths and CODEOWNERS integration. — [Tach configuration docs](https://docs.gauge.sh/usage/configuration)
  - Maintenance status is unclear: a fork (DTach) calls the original "unmaintained". — [DTach on PyPI](https://pypi.org/project/dtach)
- **Spring Modulith (reference 2.1.1)**
  - By default each direct sub-package of the main package is a module.
  - **Simple module** (no sub-packages): the API is the package's public types.
  - **Advanced module** (has sub-packages): the base package is the API and sub-packages are internal.
  - `@NamedInterface("spi")` exposes extra packages. `@ApplicationModule(allowedDependencies = "order :: spi")` names an allowed dependency at module or named-interface level, and `"order :: *"` allows all of a module's named interfaces.
  - `type = OPEN` modules allow internal access, for migrating legacy code.
  - `@Modulithic(sharedModules = …)` declares shared modules, which `allowedDependencies` allows regardless.
  - Nested modules are reachable only through their parent.
  - The compiler does not stop references to public types in internal packages; only verification does. — [Spring Modulith Fundamentals 2.1.1](https://docs.spring.io/spring-modulith/reference/fundamentals.html); [ApplicationModule javadoc](https://docs.spring.io/spring-modulith/docs/1.0.0-RC1/api/org/springframework/modulith/ApplicationModule.html)
- **Packwerk**
  - A package is declared in `package.yml`, with `dependencies` and optional `enforce_layers` + `layer` (layers are defined in `packwerk.yml`).
  - Existing violations are recorded in `package_todo.yml` (renamed from `deprecated_references.yml` in 2.3.0). — [packwerk-extensions](https://www.rubydoc.info/gems/packwerk-extensions); [Packwerk USAGE](https://github.com/isabella232/packwerk/blob/main/USAGE.md)
  - Shopify removed privacy checks (`app/public`) from core Packwerk in 3.0. They "pushed Packwerk toward API design instead of dependency management", broke Rails layout conventions, and led to poorly documented public code. Privacy now lives in extensions. — [Shopify, "A Packwerk Retrospective", 2024-02-07](https://shopify.engineering/a-packwerk-retrospective)
  - pks (Rust reimplementation, v0.2.40) keeps five checkers: `enforce_dependencies`, `enforce_privacy`, `enforce_visibility`, `enforce_layers`, `enforce_folder_privacy`. Ignores are written as `enforcement_globs_ignore` with a `reason`. — [pks README](https://docs.rs/crate/pks/latest/source/README.md)
- **ArchUnit (1.5.1)**
  - `layeredArchitecture().layer(name).definedBy(pkg).whereLayer(x).mayOnlyBeAccessedByLayers(...)` or `mayNotBeAccessedByAnyLayer()`.
  - `slices().matching("..app.(*)..").should().beFreeOfCycles()` or `notDependOnEachOther()`.
  - `adhereToPlantUmlDiagram`: PlantUML components with `<<stereotypes>>` mapped to packages.
  - `FreezingArchRule.freeze(rule)` records existing violations and fails only on new ones. — [ArchUnit User Guide](https://www.archunit.org/userguide/html/000_Index.html)
- **import-linter (Python)**
  - Contract types:
    - `forbidden`: one set of modules must not import another;
    - `protected`: no direct imports except from an allow-list;
    - `layers`;
    - `independence`: a set of modules must not depend on each other;
    - `acyclic siblings`. — [import-linter contract types](https://import-linter.readthedocs.io/en/latest/contract_types/)
- **go-arch-lint (Go)**
  - `.go-arch-lint.yml`: `components` mapped by path; `deps.<component>.mayDependOn` (allow-list of components); `canUse` (allowed vendor/external libraries); `commonComponents` (usable by everyone). — [go-arch-lint on pkg.go.dev](https://pkg.go.dev/github.com/fe3dback/go-arch-lint); [Habr article](https://habr.com/en/articles/751174)
- **Bazel**: narrowing a visibility list is also a deprecation tool. Existing users keep access while new ones are blocked. — [Bazel: Visibility](https://bazel.build/concepts/visibility)
- **Nx**: tags are free-form strings, and the community convention is two dimensions, `scope:*` and `type:*`. The page I fetched shows only `scope:` examples, so the multi-dimension convention is not confirmed there. — [Nx: Enforce module boundaries](https://nx.dev/features/enforce-module-boundaries)

### Inferences
Mapping each concept to the tools that implement it gives a minimal vocabulary for rules.json:

| Concept | Tools |
|---|---|
| `modules[]: {name, paths[]}` | all tools |
| `modules[].dependsOn[]` (allow-list) | Tach `depends_on`, Modulith `allowedDependencies`, Packwerk `dependencies`, go-arch-lint `mayDependOn`, mille `allow` |
| `modules[].public[]` (paths or globs open to outsiders; the rest private) | Tach `expose`, Modulith base package / named interface, Packwerk public folder, Bazel visibility |
| `layers[]` (ordered, top first) plus `modules[].layer` | Tach, Packwerk, ArchUnit, import-linter, mille |
| `modules[].utility: true` or `shared[]` | Tach `utility`, Modulith `sharedModules`, go-arch-lint `commonComponents` |
| `noCycles: true` (global) | all tools |
| `external` allow-list per module (optional) | mille `external_allow`, go-arch-lint `canUse` |

Optional extras: an inbound `visibility[]`, and a baseline/todo file for adoption (Packwerk `package_todo.yml`, ArchUnit freeze, Tach `unchecked`).

- **Public interface** is the one concept with a documented failure in a mature system (Packwerk dropped it). The lesson: keep "public" as a path-level rule (which folder or file is the entry) rather than a symbol-level API design tool.
- **Deny-lists**: Tach `cannot_depend_on`, import-linter `forbidden` and mille `opt-out` exist, but allow-lists dominate. A minimal model can be allow-only.

### Gaps
- I did not confirm whether Tach layers are closed (only the next layer down) or open (any lower layer). The docs page does not say.
- Tach's `[[interfaces]] data_types` key was not on the configuration page I read.

## Q3. How do these models treat vertical slices, package-by-layer, hexagonal (ports/adapters) and framework layouts?

### Takeaway
Most tools are layout-agnostic: a module or layer is whatever paths or packages you map to it. Vertical slices become modules with allow-lists; package-by-layer becomes ordered layers. Few tools mix both, and only ArchUnit (onion) and jMolecules ship named presets for hexagonal or onion.

Framework layouts are handled with exclusions, catch-all "root" modules, "open"/"unchecked" modules, or custom detection strategies. Shopify's experience warns that modules drawn by domain name rather than by real runtime dependencies produce misleading results.

### Cited Findings
- **ArchUnit `onionArchitecture()`**
  - Building blocks: `domainModels`, `domainServices`, `applicationServices`, `adapter(name, pkg)`.
  - Rules: the domain does not depend on the application or adapters; adapters may use the domain and application; no adapter depends on another adapter.
  - Vertical slices use `slices().matching(...)` with cycle checks or "not depend on each other". — [ArchUnit User Guide 1.5.1](https://www.archunit.org/userguide/html/000_Index.html)
- **jMolecules**: hexagonal ports and adapters (primary/secondary), onion rings and layers are separate artifacts. A role can be applied to a whole package through `package-info.java`. — [jMolecules GitHub](https://github.com/xmolecules/jmolecules)
- **Two axes at once**: mille's example combines layers (`domain`, `usecase`) with naming rules that forbid infrastructure terms such as `aws` and `gcp` in domain code. — [mille README](https://docs.rs/crate/mille/latest/source/README.md)
- **Spring Modulith (vertical slices first)**: modules are top-level packages (by feature) and internals are sub-packages. Layering inside a module is not modelled; jMolecules covers that. — [Spring Modulith Fundamentals 2.1.1](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- **Spring Modulith (framework/legacy escape hatches)**: ArchUnit predicates exclude packages; `detection-strategy=explicitly-annotated` or a custom `ApplicationModuleDetectionStrategy` changes how modules are found; `additionalPackages` adds root packages. — [Spring Modulith Fundamentals 2.1.1](https://docs.spring.io/spring-modulith/reference/fundamentals.html)
- **Tach**: `root_module` (`ignore`/`allow`/`dependenciesonly`/`forbid`) decides how code outside any declared module is treated, which covers framework glue and entry points. — [Tach configuration docs](https://docs.gauge.sh/usage/configuration)
- **Shopify**
  - Developers group code "by naming and semantics rather than by how it runs".
  - Components now act as top-level groupings over one or more packages, so teams can own domains while packages stay the modular units.
  - Packwerk misses implicit dependencies (routes, fixtures, initializers, autoload), so zero violations does not mean a package boots in isolation. — [Shopify, "A Packwerk Retrospective", 2024-02-07](https://shopify.engineering/a-packwerk-retrospective)

### Inferences
- A two-level model covers vertical slices, package-by-layer and hexagonal without naming any of them:
  - **outer level:** `modules` (slices, with dependsOn and public);
  - **inner level, optional:** `layers` applied inside every module, as path patterns relative to the module root (for example `domain/**`, `app/**`, `adapters/**`).
- Hexagonal is then just layers named domain/ports/adapters plus a rule that adapters do not depend on each other. ArchUnit's onion rule is a ready template.
- Framework glue (DI wiring, `cmd/`, routers, migrations) needs a declared escape hatch, such as Tach's `root_module` or Modulith's exclusions. Otherwise it becomes noise.

### Gaps
- None of the sources I read gives a standard way to express "layers inside each module" declaratively across tools. I found no declarative cross-tool example for it.

## Q4. How do these models treat data ownership (tables per module)?

### Takeaway
None of the code-boundary tools I surveyed model table ownership. Spring Modulith's fundamentals page, Packwerk and the Shopify retrospective say nothing about it, and Backstage only lists databases as "Resources". The modular-monolith literature puts data ownership in the database:
- a schema per module;
- a DB role per module, granted only its own schema;
- a DbContext/repository per module;
- cross-module reads through views or event-built read models, with architecture tests on the code side.

A rules.json could carry `modules[].tables` or a `schema` field, but it would have to be enforced by a separate check, such as a migration/SQL scan or DB grants. It is not an import rule.

### Cited Findings
- **Jovanović, isolation levels**: four levels of data isolation for modular monoliths — separate tables, separate schemas, separate databases, and different persistence per module. He starts with logical isolation. — [Jovanović, "Modular Monolith Data Isolation"](https://milanjovanovic.tech/blog/modular-monolith-data-isolation)
- **Jovanović, enforcement in the database**: a schema per module; a dedicated login role per module that owns that schema, with privileges only on it and its own `search_path` and connection string; one DbContext per module with `HasDefaultSchema` and its migration history kept in that schema; cross-module reads through a read-only view (for example `public.order_summary`) or an event-built read model instead of cross-schema joins; row-level security only if needed. — [Jovanović, "How to Keep Your Data Boundaries Intact in a Modular Monolith", 2025-08-02](https://milanjovanovic.tech/blog/how-to-keep-your-data-boundaries-intact-in-a-modular-monolith)
- **Jovanović, schema vs database per module**: with a schema per module, cross-module transactions are possible but discouraged. With a database per module they are impossible, which forces sagas and the outbox pattern. He recommends starting with schemas. — [Jovanović, "Schema-Per-Module vs Database-Per-Module"](https://milanjovanovic.tech/blog/schema-per-module-vs-database-per-module)
- **Jovanović, .NET walkthrough**: each module has its own schema and DbContext, cross-module calls go only through Contracts projects plus an in-process event bus, and architecture tests fail the build on boundary crossings. — [Jovanović, "How to Build a Modular Monolith in .NET Step by Step"](https://milanjovanovic.tech/blog/build-modular-monolith-dotnet-step-by-step)
- **Grzybek's reference repo** (kgrzybek/modular-monolith-with-ddd) reportedly gives each module its own schema and shares no data. This is secondary-sourced; I did not verify it in the repo. — [Jovanović, "Schema-Per-Module vs Database-Per-Module"](https://milanjovanovic.tech/blog/schema-per-module-vs-database-per-module); [wiki summary of kgrzybek repo](https://aleburrascano.github.io/software-architecture-design/wiki/sources/Modular-Monolith-with-DDD---kgrzybek)
- **Shopify retrospective**: does not discuss data ownership or tables. — [Shopify, 2024-02-07](https://shopify.engineering/a-packwerk-retrospective)
- **Backstage**: models databases as Resources that a component depends on. This is catalog only, with no enforcement. — [Backstage: System Model](https://backstage.io/docs/features/software-catalog/system-model)

### Inferences
- If rules.json includes data ownership, keep it to one optional field, `modules[].tables: ["loan_*", …]` or `modules[].schema`.
- Enforce that field with a separate checker:
  - scan migrations or SQL/ORM table names against their owning module; table names are strings, so an import graph cannot see them;
  - or generate DB grants, a role per module.
- This sits outside the import-graph model and should be treated as a separate rule family.
- Of the three, the role-per-schema approach is the only one that fails at runtime rather than at lint time. It also costs the most to adopt in an existing single-schema database.

### Gaps
- I did not verify whether Spring Modulith's verification or observability pages (outside "Fundamentals") or the jMolecules/jQAssistant integration model persistence ownership. The fundamentals page does not.
- I did not open Grzybek's own repository or articles to confirm his schema-per-module claim first-hand.
