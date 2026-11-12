# Keeping project-owned templates and scaffolding generators in sync with conventions

Scope: copier, cookiecutter + cruft, Backstage software templates, Nx generators, Rails generators, plop, Hygen, Angular schematics, dotnet new, gonew (Go). Research done 2026-11-11. About 17 fetch/search calls. Several official pages did not cover the sub-topic asked; those are listed under Gaps rather than filled from memory.

## 1. Renaming identifiers in every case form, and pluralization (irregular and uncountable words)

### Takeaway
Two models exist. **Placeholder templates** (Nx, Angular, plop, Hygen, Rails, copier/cookiecutter Jinja) give the author a set of case helpers and let them pick a form at each site. **Real-code templates** (dotnet new `sourceName`, gonew) swap one literal token that has to survive every derived form. Only Rails ships a project-configurable inflection table for irregular and uncountable words. Hygen exposes an inflection library. dotnet's docs warn that a badly chosen token silently produces non-compiling output.

### Cited Findings
- **dotnet new `sourceName`:** a literal string in source files and file names, "replaced with the name the user provides via `-n`". Symbols add `replaces` (in content) and `fileRename` (in names). The docs say the engine "doesn't require you to inject special tokens", and that you "can build, run, and debug a template's source project exactly like a normal .NET project". Adding tokens that aren't valid source code means "you can't build, run, or debug the source project". — [Microsoft Learn: .NET templates for authors](https://learn.microsoft.com/en-us/dotnet/core/tools/custom-templates)
- **dotnet value forms:** `sourceName` is replaced in five default forms: identity, namespace, class name, lower-case namespace and lower-case class name. `Template.1` becomes `Template._1`, `Template__1`, `template._1` and `template__1`. The docs recommend a source name whose forms all differ. A name like `template1` yields the same string in every form, "As the result, this code won't compile as namespace and class are not using correct names." — [dotnet/templating wiki: Naming and default value forms](https://github.com/dotnet/templating/wiki/Naming-and-default-value-forms)
- **Rails inflections:** configured with `ActiveSupport::Inflector.inflections(:en) { |inflect| ... }`.
  - `irregular 'person', 'people'` works both ways, takes strings only, and removes the word from the uncountable list.
  - `uncountable %w( money information rice )`.
  - `plural` and `singular` take regex rules.
  - `acronym 'HTML'` keeps `MyHTML` → `my_html`. A pluralized acronym needs its own entry (`acronym 'APIs'`).
  - "New rules are added at the top," so project rules beat the built-in ones.
  - Source: [Rails API: ActiveSupport::Inflector::Inflections](https://api.rubyonrails.org/classes/ActiveSupport/Inflector/Inflections.html)
- **Rails generators:** extend `Rails::Generators::NamedBase` and get `name`, `file_name` and `class_name`. Templates use `plural_table_name` and `human_name.pluralize`. — [Rails Guides: Creating and Customizing Rails Generators](https://guides.rubyonrails.org/generators.html)
- **Hygen:** `h.inflection` gives "pluralize, singularize and more". `h.changeCase` wraps change-case (camel, snake, param). A capitalized `Name` is available alongside `name`. — [Hygen templates docs (repo)](https://raw.githubusercontent.com/jondot/hygen/master/hygen.io/docs/templates.md)
- **plop:** built-in case helpers are camelCase, snakeCase, dashCase/kebabCase, dotCase, pathCase, pascalCase/properCase, lowerCase, sentenceCase, constantCase and titleCase. The docs show no pluralization helper. — [plop documentation](https://plopjs.com/documentation/)
- **gonew (Go):** "makes a copy of the srcmod module, changing its module path to dstmod". The page describes no identifier renaming beyond the module path and says the tool is "highly experimental". — [pkg.go.dev: gonew](https://pkg.go.dev/golang.org/x/tools/cmd/gonew)

### Inferences
- With a real-code template, the token is the whole renaming spec. Pick one that is distinct in every case form, as dotnet advises. Then the rename is a set of literal swaps, one per form: `Widget`, `widget`, `widgets`, `WIDGET`, `widget_items`. Any form not listed in the swap table survives into the output unchanged. That failure is silent unless the output is compiled and tested.
- Plurals are the weakest point of every tool except Rails. Generators that derive the plural automatically get irregular words wrong (person→persons) and uncountable ones wrong (equipment→equipments). The safe pattern is to accept the plural as an explicit input with a computed default, or to keep a project-level exceptions table (the Rails `inflections.rb` model).
- Acronyms (ID, URL, API) are a separate failure class. Rails needs explicit `acronym` entries, and Go naming has the same problem (`userID`, not `userId`).

### Gaps
- Nx `names()` (className, propertyName, constantName, fileName) and Angular `strings` (dasherize, classify, camelize) helpers: both official doc pages returned 404 or did not cover them, so they are unverified this session.
- I found no source on how copier or cookiecutter templates handle pluralization. Jinja has no built-in inflector, and I found no official copier guidance on it.
- gonew: the page does not say whether in-file import paths are rewritten (they likely are, but this is unverified).

## 2. Testing that generated output compiles and passes tests in CI; golden/snapshot testing

### Takeaway
There are three testing styles.
- **Unit tests on an in-memory tree:** Nx `createTreeWithEmptyWorkspace`, Rails `run_generator` plus assertions, and Angular's virtual Tree.
- **Snapshot/golden tests of the whole output:** dotnet Template Verifier, built on Verify, with `.received`/`.verified` folders and scrubbers.
- **Compile-the-template-itself:** dotnet real-code templates and gonew modules build and test as ordinary projects.

The strongest guarantee comes from generating into a scratch workspace in CI and running the real build and tests there. Of the official docs I read, only dotnet's tooling is explicitly built for checking a whole instantiation.

### Cited Findings
- **dotnet Template Verifier** is "an engine for snapshot testing of templates instantiations". It "creates a serialized version of outputs of tested scenario and compares those with stored snapshot".
  - It compares generated files (include/exclude patterns; binaries and obj excluded by default), optionally stdout/stderr, and the exit code (`--fail-expected` for negative cases).
  - A mismatch writes a `.received` folder. You approve by placing files in `.verified`.
  - `CustomScrubbers` normalize volatile content.
  - CLI: `dotnet dotnet-template-authoring verify`.
  - Source: [dotnet/templating wiki: Templates Testing Tooling](https://github.com/dotnet/templating/wiki/Templates-Testing-Tooling)
- **Microsoft's own template packages** (Microsoft.Extensions.AI templates, Microsoft.Agents.AI templates) keep a `TemplateSnapshotTestBase` in their integration tests. — [source.dot.net TemplateSnapshotTestBase.cs](https://source.dot.net/Microsoft.Extensions.AI.Templates.Tests/TemplateSnapshotTestBase.cs.html)
- **dotnet local loop:** `dotnet new install ./mytemplate/` tests a template without packing it. Because real-code templates have no invalid tokens, the template project itself can be built and tested directly. — [Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/core/tools/custom-templates)
- **Nx:** the devkit's `createTreeWithEmptyWorkspace` creates an in-memory workspace. Tests run the generator in `beforeEach` and assert on files and project config (`readProjectConfiguration`). This comes from a third-party summary of Nx docs. — [tessl.io Nx plugin testing guide](https://tessl.io/registry/pantheon-ai/nx-plugin-toolkit/files/nx-plugin-authoring/references/testing-and-troubleshooting.md)
- **Nx test speed:** an Nx issue reports local-generator tests slowing roughly 6x, from about 30–40 ms to 190–250 ms per test, after upgrading from 17.3.2 to 18.3.3. These in-memory tests are fast but are not a compile check. — [nrwl/nx#23004](https://www.github.com/nrwl/nx/issues/23004)
- **Rails:** `Rails::Generators::Testing::Behavior` provides `run_generator`, and `Rails::Generators::Testing::Assertions` adds assertions. — [Rails Guides: generators](https://guides.rubyonrails.org/generators.html)
- **Angular schematics** stage changes on a virtual Tree. Changes are "only applied in the real file system once they're confirmed to be valid". — [angular.dev: Authoring schematics](https://angular.dev/tools/cli/schematics-authoring)
- **Backstage:** the testing story is the Template Editor's dry-run mode, which shows generated files and action logs. Template writing is called "an iterative process". — [Backstage: Writing Templates](https://backstage.io/docs/features/software-templates/writing-templates)
- **plop:** the docs have no testing section. — [plop documentation](https://plopjs.com/documentation/)
- **Copier:** recommends pre-commit hooks `check-merge-conflict` (for inline markers) and a `forbidden-files` hook for `.rej` files after updates. This is a CI guard on the update path. — [Copier: Updating a project](https://copier.readthedocs.io/en/stable/updating/)

### Inferences
- **Real compiling code as the template (example module):**
  - Pros: the template is type-checked, linted and tested by the normal CI on every commit, so it cannot rot. IDE refactors and architecture tests (for example archtest rules) apply to it, and new convention rules are enforced on it automatically.
  - Cons: renaming is limited to literal token swaps, so the token must be unique in every form. Conditional or optional parts are awkward. The example can be mistaken for a real feature, and sometimes needs excluding from routing or menus.
- **Placeholder templates (EJS/Jinja/Handlebars):**
  - Pros: flexible conditionals and per-site case control.
  - Cons: the template is not valid code, so nothing checks it until it is generated. Drift from the codebase's current conventions goes unnoticed unless CI generates a sample and builds it.
- **Golden/snapshot tests** catch unintended output changes. They do not prove the output compiles, and they have to be re-approved whenever conventions change, which causes approval fatigue. A generate-then-build-then-test job in CI is the check that actually proves "compiles and passes".
- A cheap combination: keep a real example module in the repo (always compiled and tested). Have a CI job that runs the rename on it into a temp name, including an irregular-plural name, then runs the build, `go vet` and tests on the result.

### Gaps
- I did not verify copier's own template-testing helpers (for example pytest-copier) or the cookiecutter testing plugin (pytest-cookies).
- I did not verify Angular `SchematicTestRunner` or Rails `assert_file` / `Rails::Generators::TestCase` in this session. The Rails guide names the assertions module but not individual assertions.
- I found no source quantifying the cost or benefit of snapshot tests versus compile tests for generators.

## 3. Template in the same repo vs a separate repo; absorbing template changes into already-generated code

### Takeaway
Project-wide templates (copier, cookiecutter, Backstage) usually live in a separate repo and need an explicit sync mechanism. Copier's answers file plus `copier update` (a smart diff/merge) and cruft's `.cruft.json` plus `cruft check` (CI gate) and `cruft update` are the main ones. Backstage has no native re-sync. Per-feature generators (Nx local generators, Rails `lib/templates`, plop, Hygen `_templates`) live inside the repo. They never update code they already generated; old units are changed by migrations (Angular/Nx `ng update`-style) or by hand.

### Cited Findings
- **Copier answers file:** `copier update` reads `.copier-answers.yml` and defaults to the previous answers. The docs say "**Never** update `.copier-answers.yml` manually." — [Copier: Updating a project](https://copier.readthedocs.io/en/stable/updating/)
- **How copier update works:** it regenerates the project from the old template version, diffs that against the current project, applies pre-migrations, renders the latest template, reapplies the diff, then runs post-migrations. — [Copier: Updating a project](https://copier.readthedocs.io/en/stable/updating/)
- **Copier versioning:** it reads git tags and compares them as PEP 440 versions. `--vcs-ref=HEAD` updates to the latest commit; `--vcs-ref=:current:` re-answers questions without changing the template version. — [Copier: Updating a project](https://copier.readthedocs.io/en/stable/updating/)
- **Copier conflicts and limits:**
  - Conflicts are written as `--conflict inline` (markers, the default) or `rej` (`.rej` files). The docs say "you should review those manually before committing".
  - Template files you deleted stay excluded from updates. `copier recopy` restores them but overwrites local changes.
  - Paths in `_skip_if_exists` are always ensured to exist, even during an update.
  - Source: [Copier: Updating a project](https://copier.readthedocs.io/en/stable/updating/)
- **cruft:**
  - `.cruft.json` records the template commit hash and the variables used.
  - `cruft check` exits 1 if the project is out of date with its template and is meant for CI.
  - `cruft update` shows the diff for review, applies it and updates `.cruft.json`.
  - `skip` (in `.cruft.json` or `pyproject.toml`, globs allowed) excludes files such as tests.
  - `cruft link` attaches an existing cookiecutter project to its template.
  - Source: [cruft docs](https://cruft.github.io/cruft/)
- **Backstage create-app template:** "your local app and backend packages are established at create-app time and won't automatically get these template updates." — [Backstage: Keeping Backstage updated](https://backstage.io/docs/getting-started/keeping-backstage-updated)
- **Red Hat Developer Hub (Backstage distro):** versions templates with the `catalog:scaffolded-from` and `catalog:template:version` actions, and notifies owners when a template version is bumped. It records lineage but does not sync code. — [Red Hat Developer Hub: Configuring templates](https://docs.redhat.com/de/documentation/red_hat_developer_hub/1.9/html/customizing_red_hat_developer_hub/configuring-templates)
- **Community annotator plugin:** `scaffoldedFrom` relations from `@backstage-community/plugin-scaffolder-backend-module-annotator` track which components came from which template. — [Red Hat Jira RHIDP-7569](https://issues.redhat.com/browse/RHIDP-7569)
- **The disconnect in general:** "The template and the generated project are disconnected. When you fix a security vulnerability in the template, existing projects don't automatically receive that fix." The same book describes Renovate opening pull requests against projects that pin a template manifest version. — [Packt book excerpt "The upgrade problem"](https://subscription.packtpub.com/book/programming/9781806380138/12/ch12lvl1sec02/the-upgrade-problem)
- **Rails in-repo overrides:** Rails looks in the app's `lib/templates/` before the generator's own `source_root`, so a project can own and evolve its templates in-repo. `.tt` marks a template file, and literal ERB in output must be escaped as `<%%`. — [Rails Guides: generators](https://guides.rubyonrails.org/generators.html)
- **In-repo generator homes:** Hygen keeps templates under `_templates` in the repo, with "meta data [that] lives directly in the template it refers to" ([Hygen templates docs](https://raw.githubusercontent.com/jondot/hygen/master/hygen.io/docs/templates.md)). plop uses a `plopfile.js` at the project root ([plop documentation](https://plopjs.com/documentation/)).

### Inferences
- For per-module templates inside a monolith, the separate-repo plus 3-way-merge model (copier/cruft) is overkill. Keep the template in the same repo so a convention change and the template change land in one PR. Old modules are then brought forward by an explicit codemod or migration step, or by hand, with architecture tests (archtest) as the detector.
- cruft's `check` idea carries over to a monorepo: a CI check that every module conforms to rules the template embodies. For example, every module has its registration, test file and migration. This catches drift that is otherwise invisible.
- Copier's lesson that the answers file must not be hand-edited generalizes: if generation inputs (name, plural, table name) are recorded, record them in a machine-owned file.

### Gaps
- I did not research Nx or Angular `ng update` migration generators (the mechanism that updates already-generated code in those ecosystems).
- I found no authoritative Spotify engineering post in this session on how Spotify propagates template changes (for example its fleet-management or "Fleetshift" work). The 2026 appscale.blog article on golden-path template drift turned up in search, but it is a vendor blog and I did not read it.
- Yeoman (`yeoman-test`, conflict resolution on re-run) was not covered due to the tool-call budget.

## 4. Registering the new unit (wiring, routing, DI, migrations) and detecting a missed registration

### Takeaway
Generators register new units by editing existing files at anchor points:
- Rails `route` and `insert_into_file`
- plop `modify`/`append` with a regex `pattern` and `unique`
- Hygen `inject: true` with `after`/`before`/`skip_if`
- Angular/Nx editing a virtual Tree
- Backstage `catalog:register` as a pipeline step

I found no tool documenting a built-in detector for missed registrations. Detection comes from tests or the build.

### Cited Findings
- **Rails:** "the `route` action adds an entry to the `config/routes.rb` file". Scaffold output shows `route resources :users` and a `db/migrate/...` migration. `insert_into_file` is available as a Thor helper. — [Rails Guides: generators](https://guides.rubyonrails.org/generators.html)
- **plop:**
  - `modify` edits an existing file at a RegExp `pattern` (end of file by default) with capture groups, plus an optional `transform`.
  - `append` inserts at a pattern, with `unique: true` by default to avoid duplicate entries.
  - `add` takes `skipIfExists`.
  - Source: [plop documentation](https://plopjs.com/documentation/)
- **Hygen:** `inject: true` with `after:`/`before:` regex anchors. `skip_if:` prevents double insertion: "In almost all cases you want to ensure you're not injecting content twice". `unless_exists` and `sh:` (run a shell command, for example a migration) are also available. — [Hygen templates docs](https://raw.githubusercontent.com/jondot/hygen/master/hygen.io/docs/templates.md)
- **Angular:** a Rule takes a Tree and returns a Tree, with Create/Rename/Overwrite/Delete actions applied atomically once valid. Schematics themselves register in `collection.json`. — [angular.dev: Authoring schematics](https://angular.dev/tools/cli/schematics-authoring)
- **Backstage:** registration is an explicit step (`catalog:register` after `publish:github`). `if: failure()`/`always()` steps can clean up, for example by deleting a created repo. — [Backstage: Writing Templates](https://backstage.io/docs/features/software-templates/writing-templates)

### Inferences
- **Regex-anchor injection is fragile:** it breaks silently when someone reformats the anchor. Hygen's `skip_if` and plop's `unique` only prevent duplicates; they don't detect a missing insertion.
- **Two robust patterns for detecting a missed registration:**
  - Make the omission a compile error, for example a central list the compiler checks, or an interface that must be implemented.
  - Make it a test failure, for example an architecture or registry test asserting every module package is wired into the router, DI container and migration set.
- **For Go:** an archtest-style rule ("every `internal/<module>` package is imported by the wiring file") or a test that boots the router and lists routes per module catches what injection misses.
- **Migrations are a common miss:** the generator should create the migration file. A test comparing model `TableName()` values against applied migrations closes the gap; AGENTS.md here already notes that table names link to migrations only through a string.

### Gaps
- I found no official doc from any of these tools that describes detecting a missed registration after generation. The above is inference.

## 5. Guidance on AI agents using templates/generators instead of writing from scratch

### Takeaway
Nx is the most explicit. It positions generators as the deterministic scaffolding layer that AI should invoke and then adapt. In February 2026 it moved from MCP tools to "skills" that teach agents when to use generators and how to verify the output, and it reports more generator use and more verification in its own benchmarks. Angular's CLI MCP server has no generate tool. Agents run `ng generate` themselves, use the MCP server for best-practice rules, and use `run_target` to build and test.

### Cited Findings
- **Nx "Enhance AI" docs:** AI invokes Nx generators for predictable scaffolding, then adapts the result to the workspace, because generators "produce consistent results every time". `npx nx configure-ai-agents` sets up the MCP server, agent files and skills. — [Nx: Enhance AI](https://nx.dev/docs/features/enhance-ai); [Nx blog: Nx generators AI integration](https://nx.dev/blog/nx-generators-ai-integration)
- **Nx MCP server:** exposes `nx_generators` (list) and `nx_generator_schema` (options schema). — [Nx MCP reference](https://nx.dev/docs/reference/nx-mcp)
- **"Why we deleted most of our MCP tools"** (Max Kless, Nx blog, Feb 17 2026):
  - Agents can run the CLI, so data-returning MCP tools were redundant and token-heavy. "Agents need domain knowledge more than data access."
  - The generator skill teaches "how and when to use Nx generators, follow workspace conventions, and scaffold code consistently", and "explains what generators are available, when to reach for them, and how to verify the output".
  - In Nx's benchmarks, skills led to "significantly more generator usage", and agents ran verification "far more often". The post gives no figures in the text I read, and these are vendor claims.
  - Source: [Nx blog](https://nx.dev/blog/why-we-deleted-most-of-our-mcp-tools)
- **Turning agent code into generators:** Nx also has a post on having an agent extract an Nx generator from existing code. I did not read the full text. — [Nx blog: agent-extract-nx-generator](https://nx.dev/blog/agent-extract-nx-generator)
- **Angular CLI MCP tools:** `get_best_practices`, `search_documentation`, `list_projects`, `run_target` (build/test/lint), `onpush_zoneless_migration` (plan only), `ai_tutor` and the devserver tools. The page has no dedicated generate or schematics tool, and `--read-only` limits the server to non-mutating tools. — [angular.dev: Angular CLI MCP server](https://angular.dev/ai/mcp)

### Inferences
- The industry direction (Nx 2026) is to tell the agent which generator exists, when to use it and how to verify, via skills or instructions. Wrapping generation behind an MCP tool is no longer the recommended route. That matches an `api-module`-style skill that tells the agent to scaffold from the template and then run build, tests and archtest.
- "Generate, then adapt, then verify" is the consistent loop across Nx and Angular. The verify step (build, test, lint, architecture rules) is what keeps agent edits from drifting off convention after scaffolding.
- An agent-facing template benefits most from being real compiling code. The agent can read it as an example, and CI keeps it honest, while placeholder syntax is noise an LLM may copy literally.

### Gaps
- No independent (non-vendor) evaluation of generator use by AI agents was found.
- Rails has no official AI/MCP guidance on generators that I found in this session (not searched specifically).
