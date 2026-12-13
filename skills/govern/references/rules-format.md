# `.conventions/rules.json`

One file per independently built half. `prove.py` reads `check` and `rules`;
build-unit reads `units` and `templates`. Other keys are free:
the project may add what its own checks read.

```json
{
  "version": 2,
  "check": ["make", "check"],
  "timeout": 900,
  "shared": "../docs/adr/0004-error-body.md",
  "units": {
    "kind": "module",
    "at": "services/{name}",
    "shared": ["lib/"],
    "wiring": ["cmd/server/wiring.go"],
    "layers": ["domain", "application", "adapters"]
  },
  "templates": [{"name": "lean-module", "dir": ".conventions/templates/lean-module", "placeholder": "sample-item",
                 "sample": "services/example-module",
                 "from": {"unit": "services/tag", "checked": "2026-11-30"}}],
  "rules": [
    {
      "id": "no-cross-module-import",
      "status": "enforced",
      "statement": "A service never imports another service; it declares an interface and wiring passes the implementation.",
      "adr": "docs/adr/0002-layout.md",
      "enforcer": {"tool": "golangci-lint depguard", "at": ".golangci.yml", "ref": "no-cross-module"},
      "violation": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/services/order\"\n"}
      ],
      "legal": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/lib/httpx\"\n"}
      ],
      "exceptions": [{"path": "services/legacy/", "reason": "ADR-0007", "expires": "2027-03-31"}]
    },
    {"id": "tenant-filter", "status": "off", "off": {"reason": "single company, ADR-0001"}},
    {"id": "pagination", "status": "off", "off": {"reason": "lists stay under 200 rows; cursor paging past that, ADR-0005", "revisit": "2027-03-31"}},
    {"id": "no-direct-now", "status": "candidate", "adr": "docs/adr/0003-time.md",
     "enforcer": {"tool": "ruff TID251", "at": "pyproject.toml", "ref": "datetime.datetime.now"},
     "violation": [{"path": "app/orders/zz_probe.py", "content": "from datetime import datetime\nx = datetime.now()\n"}],
     "legal": [{"path": "app/orders/zz_probe.py", "content": "from app.shared.clock import now\n"}]},
    {"id": "audit", "status": "candidate", "proposed": "who changed what is undecided: QUESTIONS.md Q2"}
  ]
}
```

- `shared`: a path, or a list of paths, to the root ADRs a half follows.
- `check`: the one command CI runs, as an argv list (or a shell string).
- `timeout`: seconds one check run may take (default 900). prove.py kills a
  run past it, children included, and counts it as a failure: a hung probe
  is never a caught violation.
- `units.at`: the unit folder pattern, e.g. `src/{layer}/{name}`. Every
  folder it matches is a unit, and each is best touched by at least
  one enforced rule: a probe inside it, or a `rules[].covers` entry naming
  it. A unit no rule reads drifts with nothing to catch it, so prove.py
  prints a NOTE for it after the first real unit exists (a template `sample` stands
  in before that). A unit deliberately outside the rules needs
  `units.exempt`: `[{"unit": "legacy", "reason": "generated, ADR-0009"}]`.
- `rules[].covers`: unit names this rule applies to, for a global rule whose
  probes cannot live in every unit; `["*"]` means every unit (use it for
  `known-places`, `unit-shape`, `no-cycles`). A name that is not a unit
  fails once `units.at` matches one: a typo must not pass as coverage
  (while a template `sample` stands in for the first unit there is nothing
  to check it against). Unit names must be unique under `units.at`, since
  `covers` matches by name; two folders with one basename get a NOTE asking for
  a rename or a narrower pattern.
- `units.layers`: for a layered or hexagonal unit, its layer folders, inner
  first. Each needs a `layer-<name>` rule (what that layer may import: the
  layers inside it and shared code, with probes) or that id marked
  `off`. The layer folder must hold at least one file, and the
  rule's legal probe must live inside that layer (`services/a/domain/x.go`):
  a layer with no code is a name, not a boundary. prove.py prints a NOTE when
  a layer has no rule, or a template has two or more layer folders (`domain`, `application`,
  `usecases`, `ports`, `adapters`, `infrastructure`) and `layers` is unset;
  `"layers": []` says they are not layers.
- `rules[].id`: kebab-case, or the tool's own rule name when a tool prints one
  (`fsd/public-api`, `TestOutside`); the enforcer prints it on failure. Ids are unique: an ADR, a review finding and a tenant check all cite
  the id, so two rules may never share one.
- `violation` / `legal`: every enforced rule needs both. A legal file that
  passes is what shows the check runs at all; without one, a tool that
  crashes on every input looks like it catches everything. Written by the owner's confirmation in step 2, each
  file alone into a scratch copy. Use a probe-looking name (`zz_probe`) so a
  leftover is obvious.
- `templates[]`: what build-unit copies. `dir` is the unit folder itself, or a
  folder that mirrors project paths with the unit innermost; it must exist
  and hold at least one file. `placeholder` is the name used inside it
  (`sample-item`); build-unit renames every case form of it, so pick one of
  three characters or more.
- `templates[].sample`: the path prove copies the template to, in
  scratch only, to rename the placeholder and run the check with it placed.
  Keep it after the first real unit: that is what keeps the template itself
  building and tested once the units point their probes elsewhere. Name it
  like a real unit, never the placeholder. An entry may be
  `{"from": "migrations", "to": "src/migrations/x"}` to place one part
  elsewhere. A check that requires every unit to be wired must exempt this
  path. Without `sample` the template is listed as not proven.
- `templates[].from`: where the template came from, exactly one
  of `{"unit": "services/tag", "commit": "a1b2c3d", "checked":
  "YYYY-MM-DD"}` (a real unit that exists, and when the template was last
  compared with it), `{"source": "<skill or URL>", "checked":
  "YYYY-MM-DD"}`, or `{"proposal": "QUESTIONS.md Q4"}` together with
  `templates[].proposed`. `checked` is at most 366 days old.
- `templates[].doc` (default `<dir>.md`, e.g.
  `.conventions/templates/module.md`): what each folder holds and what it
  may import, and the placeholder. It sits beside the template, never
  inside it: inside, it would be copied into every unit.
- `templates[].proposed`: the question the owner answers before units copy
  the template; prove.py marks it unconfirmed, like a proposed rule.
- `status` (required), one of three:
  - `enforced`: the check holds it in CI and its exam is sealed. Its `adr`
    must be accepted by the owner (`Status: accepted` and a `Decided-by:`
    line): the owner's decision, not the agent's, is what makes a rule bind
    everyone. Write the mistake that called for it (an incident, a reverted
    commit, a review comment) in that ADR's text; prove.py does not grade it.
    It needs `violation` and `legal` probes.
  - `candidate`: worth keeping in view, not yet the owner's. With probes, its
    exam runs and must bite but is never sealed, so a check nothing trusts
    cannot lock a later change; with none, it is listed. An undecided topic is
    a candidate with `proposed`. When the owner accepts its ADR, make it
    `enforced` and re-prove.
  - `off`: a structure rule the project does not want, or a check the owner
    chose to wait for. A decision no tool can see is not a rule: it goes on a
    `Not checked:` line in its ADR (record.md). Needs `"off": {"reason": "...", "revisit": "YYYY-MM-DD"}`; the reason
    names the ADR, `revisit` (at most 366 days ahead) is optional and says
    when to look again. An off rule may not carry probes: prove.py never runs
    them, and probes there make it look enforced. A decision to have none
    ("no feature flags") is off with the ADR that says so.

  Every decision a check holds, or should hold, has an entry in one of these
  states, and its ADR names it on the `Rules:` line.
- `revisit` (on a candidate, or inside `off`): once it passes, prove.py prints
  a `WARN` line and still passes. A calendar day is not a code change, so it
  never turns CI red; audit lists what is due.
- Retiring a rule: delete its entry, and mark its ADR `Status: superseded by
  <n>` (or rejected). An ADR that is neither accepted nor proposed may name
  ids that no longer exist; git keeps the old entry.
- `proposed`: on a candidate or off rule while its decision awaits the owner
  (`"proposed": "QUESTIONS.md Q3"`); prove.py marks it unconfirmed. An
  enforced rule is never proposed.
- `exceptions`: existing code the owner chose to keep; each needs a reason
  that points to an ADR, and an `expires` date (`YYYY-MM-DD`) the owner
  picks, at most 366 days ahead: a date in 2999 is a permanent exception
  nobody decided. Once it has passed, prove.py warns: fix the code, or renew
  it in a new ADR. It fails when the path (a glob) matches nothing: the code
  was fixed or moved, and a stale exception would hide the next violation
  written there. The same holds for `units.at`, `units.shared`,
  `units.wiring` and `enforcer.at`: after a rename they match nothing and
  the rules that read them check an empty set (`units.at` is skipped while
  a template `sample` stands in for the first unit). An exception meant to
  stay forever has no `expires` and `"permanent": "docs/adr/0007-keep-legacy.md"`
  instead: that ADR file must exist and name the exception's path. Tool
  ignore lists do not expire; this one does, which is why it lives here.
- `enforcer`: `tool` (the maintained tool that holds the rule), `at` (its
  config file, or a glob), `ref` (optional: the string in that file that is
  this rule, such as the lint rule name or the import-linter contract name;
  prove.py fails once the file no longer contains it, which catches a rule
  deleted from the tool's config) and `names` (see checks.md). Versions and
  docs links live in `interview.md` under Sources, not here. The whole `at`
  file is part of the seal: editing it re-opens `--verify` for every rule
  that reads it, and `--verify` prints the `--rule` commands that re-seal
  them.
- `rules[].check`: optional, a command for this rule alone, used instead of
  the top-level `check` when proving it. For what is not a file in the tree,
  such as a commit message: the violation is a probe message file and the
  command lints it.
  ```json
  {"id": "commit-format", "status": "enforced", "statement": "Commit subjects are Conventional Commits in English.",
   "adr": "docs/adr/0008-git.md", "enforcer": {"tool": "commitlint", "at": ".commitlintrc.json"},
   "check": ["npx", "commitlint", "--edit", "zz_probe_msg"], "runs": ".husky/commit-msg",
   "violation": [{"path": "zz_probe_msg", "content": "added stuff\n"}],
   "legal": [{"path": "zz_probe_msg", "content": "feat: add stuff\n"}]}
  ```
  The hook or CI step that runs the same linter on real commits is what
  holds the rule; this command only proves the linter bites. `runs` names
  that hook or CI file, and prove.py fails the rule when it is missing. A
file is not enough when it needs the owner's yes to run (a hook path to
set, a CI workflow to adopt): until then the rule stays `candidate`.
- Structure rules, present in every project unless `off`:
  `known-places` (a file outside unit, shared, wiring, migration and test
  places fails; root files, `docs/`, `.github/` and `.conventions/` are known
  places too), `unit-shape` (a folder inside a unit that its template lacks
  fails; the check reads the template's tree) and `no-cycles` (no import path
  returns to where it started; the enforcer is `dependency-cruiser`, `madge`,
  `import-linter` or the stack's equivalent). When `units.shared` is set,
  `shared-no-unit-import` is required too: shared code never imports a unit,
  or it becomes the one place every unit depends on and the boundary is gone.
  prove.py prints a NOTE when one of these is missing from `rules.json`; a project
  that does not want it turns it `off` with the ADR that says why.
  ```json
  {"id": "known-places", "status": "enforced", "statement": "Every file lives in a unit, shared code, wiring, migrations or tests.",
   "adr": "docs/adr/0002-layout.md",
   "violation": [{"path": "internal/helpers/zz_probe.go", "content": "package helpers\n"}],
   "legal": [{"path": "services/tag/zz_probe.go", "content": "package tag\n"}]},
  {"id": "unit-shape", "status": "enforced", "statement": "A unit has only the folders its template has.",
   "adr": "docs/adr/0002-layout.md",
   "violation": [{"path": "services/tag/zz_probe/x.go", "content": "package zz_probe\n"}],
   "legal": [{"path": "services/tag/domain/zz_probe.go", "content": "package domain\n"}]},
  {"id": "no-cycles", "status": "enforced", "statement": "No import path returns to its start.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "dependency-cruiser", "at": ".dependency-cruiser.js"},
   "violation": [[{"path": "services/a/zz_probe.go", "content": "package a\n\nimport _ \"example.com/shop/services/b\"\n"},
                  {"path": "services/b/zz_probe.go", "content": "package b\n\nimport _ \"example.com/shop/services/a\"\n"}]],
   "legal": [{"path": "services/a/zz_probe.go", "content": "package a\n\nimport _ \"example.com/shop/lib/httpx\"\n"}]},
  {"id": "shared-no-unit-import", "status": "enforced", "statement": "Shared code never imports a unit.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "eslint no-restricted-imports", "at": "eslint.config.js"},
   "violation": [{"path": "lib/zz_probe.ts", "content": "import { x } from '../features/checkout/api'\n"}],
   "legal": [{"path": "lib/zz_probe.ts", "content": "import { x } from './x'\n"}]}
  ```
  A `violation` or `legal` entry may be a list: those files are written
  together, because a cycle needs both sides. Every other probe is written
  alone, so a rule that needs a pair says so with a list.
- A unit exposes one entry file (`index.ts`, `mod.rs`, `__init__.py`, or the
  package root); another unit imports that and never a file inside it. Add a
  `public-surface` rule when the language cannot hide the internals:
  ```json
  {"id": "public-surface", "status": "enforced", "statement": "Another unit imports only a unit's entry file.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "dependency-cruiser", "at": ".dependency-cruiser.js"},
   "violation": [{"path": "services/b/zz_probe.go", "content": "package b\n\nimport _ \"example.com/shop/services/a/internal/repo\"\n"}],
   "legal": [{"path": "services/b/zz_probe.go", "content": "package b\n\nimport _ \"example.com/shop/services/a\"\n"}]}
  ```
- A layered or hexagonal unit gets one rule per layer edge, not one rule for
  the whole unit: the domain imports nothing outside the domain, the
  application imports the domain, the adapter imports both, and nothing
  imports the adapter except wiring. Each is its own rule, so a failure names
  the edge. Without them, `unit-shape` only proves the folder names and a
  domain file may import the database client.
  ```json
  {"id": "domain-no-adapter-import", "status": "enforced", "statement": "The domain imports neither the adapters nor the database client.",
   "adr": "docs/adr/0003-hexagonal.md",
   "enforcer": {"tool": "import-linter", "at": ".importlinter"},
   "violation": [{"path": "services/a/domain/zz_probe.go", "content": "package domain\n\nimport _ \"example.com/shop/services/a/adapters/postgres\"\n"}],
   "legal": [{"path": "services/a/domain/zz_probe.go", "content": "package domain\n\nimport _ \"example.com/shop/services/a/domain/money\"\n"}]}
  ```
  `unit-shape` reads the template's folders, not their contents: a template
  whose domain file imports the database teaches every new unit to do the
  same. The layer rule is what catches it, and its legal probe is the
  template's own file.
- `rules[].adr` must exist, and the ADR's `Rules:` line lists the rule
  id. A line that names a rule which is gone or points elsewhere fails; a
  missing line is a NOTE. Name the ids it decides, or `Rules: none` with the reason (a domain
  decision no check holds). An older ADR no rule cites, with neither line, is
  left alone: adopting keel does not mean annotating the whole log.
- FAIL, WARN, NOTE: prove.py fails on a record that is wrong, warns on a date
  that passed, and notes what would make the record better. Notes show only
  in a proving run, never in `--verify`. Act on them when writing a new
  record; in an existing one, only when they point at something real.
- `version` is 2. prove.py refuses any other, and names a version 1 key
  left in a rule. Bump it only when a key changes meaning.

From version 1, rewrite each rule once (2.0 has no converter):

| Version 1 | Version 2 |
|---|---|
| no status key, with `evidence` | `"status": "enforced"`, its ADR accepted with `Decided-by:`; the evidence goes into the ADR's text |
| `candidate`, `revisit` | `"status": "candidate"`, `revisit` kept |
| `open` | `"status": "candidate"`, `"proposed"`: the question |
| `deferred` | `"status": "off"`, `"off": {"reason", "revisit"}` |
| `notApplicable` | `off` for a structure rule; otherwise delete the entry |
| `proseOnly` | delete the entry; a `Not checked:` line in its ADR |
| `retired`, `retiredOn`, `replacedBy` | delete the entry; supersede its ADR |
| `enforcer.version`, `enforcer.docs` | `interview.md` Sources |
