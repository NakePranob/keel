# `.conventions/rules.json`

One file per independently built half. `prove.py` reads `check` and `rules`;
build-unit reads `units` and `templates`. Other keys are free:
the project may add what its own checks read.

```json
{
  "version": 1,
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
      "statement": "A service never imports another service; it declares an interface and wiring passes the implementation.",
      "adr": "docs/adr/0002-layout.md",
      "evidence": [{"kind": "incident", "ref": "#212", "date": "2026-08-14"}],
      "enforcer": {"tool": "golangci-lint depguard", "version": "2.1.6", "docs": "https://golangci-lint.run/...", "at": ".golangci.yml"},
      "violation": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/services/order\"\n"}
      ],
      "legal": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/lib/httpx\"\n"}
      ],
      "exceptions": [{"path": "services/legacy/", "reason": "ADR-0007", "expires": "2027-03-31"}]
    },
    {"id": "tenant-filter", "notApplicable": "single company, ADR-0001"},
    {"id": "pagination", "deferred": "lists stay under 200 rows; add cursor paging past that, ADR-0005", "revisit": "2027-03-31"},
    {"id": "utc-storage", "proseOnly": "no tool sees which clock a value came from, ADR-0003", "revisit": "2027-03-31"},
    {"id": "soft-delete", "candidate": "no unit deletes anything yet", "revisit": "2027-03-31"},
    {"id": "legacy-error-shape", "retired": "the old API is gone", "retiredOn": "2026-10-01", "replacedBy": "error-body"},
    {"id": "audit", "open": "who changed what is undecided: QUESTIONS.md Q2"}
  ]
}
```

- `shared`: a path, or a list of paths, to the root ADRs a half follows.
- `check`: the one command CI runs, as an argv list (or a shell string).
- `timeout`: seconds one check run may take (default 900). prove.py kills a
  run past it, children included, and counts it as a failure: a hung probe
  is never a caught violation.
- `units.at`: the unit folder pattern, e.g. `src/{layer}/{name}`. Every
  folder it matches is a unit, and every unit must be touched by at least
  one enforced rule: a probe inside it, or a `rules[].covers` entry naming
  it. A unit no rule reads drifts with nothing to catch it, so prove.py
  fails on it after the first real unit exists (a template `sample` stands
  in before that). A unit deliberately outside the rules needs
  `units.exempt`: `[{"unit": "legacy", "reason": "generated, ADR-0009"}]`.
- `rules[].covers`: unit names this rule applies to, for a global rule whose
  probes cannot live in every unit; `["*"]` means every unit (use it for
  `known-places`, `unit-shape`, `no-cycles`). A name that is not a unit
  fails once `units.at` matches one: a typo must not pass as coverage
  (while a template `sample` stands in for the first unit there is nothing
  to check it against). Unit names must be unique under `units.at`, since
  `covers` matches by name; two folders with one basename fail and ask for
  a rename or a narrower pattern.
- `units.layers`: for a layered or hexagonal unit, its layer folders, inner
  first. Each needs a `layer-<name>` rule (what that layer may import: the
  layers inside it and shared code, with probes) or that id marked
  `notApplicable`. The layer folder must hold at least one file, and the
  rule's legal probe must live inside that layer (`services/a/domain/x.go`):
  a layer with no code is a name, not a boundary. prove.py fails when a
  template has two or more layer folders (`domain`, `application`,
  `usecases`, `ports`, `adapters`, `infrastructure`) and `layers` is unset;
  `"layers": []` says they are not layers.
- `rules[].id`: kebab-case letters, digits and hyphens, printed by the enforcer on
  failure. Ids are unique: an ADR, a review finding and a tenant check all cite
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
- `templates[].sample` (required): the path prove copies the template to, in
  scratch only, to rename the placeholder and run the check with it placed.
  Keep it after the first real unit: that is what keeps the template itself
  building and tested once the units point their probes elsewhere. Name it
  like a real unit, never the placeholder. An entry may be
  `{"from": "migrations", "to": "src/migrations/x"}` to place one part
  elsewhere. A check that requires every unit to be wired must exempt this
  path.
- `templates[].from` (required): where the template came from, exactly one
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
- `proposed`: on any rule, while its decision awaits the owner
  (`"proposed": "QUESTIONS.md Q3"`); prove.py marks the rule unconfirmed.
- `evidence`: required on every enforced rule: the mistake the rule answers
  to, as a list of `{"kind": "incident"|"commit"|"review"|"test"|"decision", "ref":
  "...", "date": "YYYY-MM-DD"}`. `ref` is an issue or incident id, a short or
  full commit sha that exists in this repository's history, a review or PR
  reference, a test path that must exist, or for `decision` the path of an
  accepted ADR with the owner's `Decided-by:` line (the owner chose the rule
  up front, as in a new project's structure; an agent's own recommendation
  is never a decision);
  a date in the future fails. A shallow clone cannot see older commits, so
  prove.py does not fail an absent commit there (set `fetch-depth: 0` to check
  it); evidence from another repository is `incident`, `review` or `test`, never
  a commit. A rule no mistake has called for is decoration:
  leave it off `rules.json`, or mark it `candidate` with a `revisit` date. A
  `proposed` rule waits for the owner's answer before it cites evidence.
  Evidence is part of the seal: citing a different mistake re-opens `--verify`.
- `candidate`: the rule is worth keeping in view but no mistake has called for
  it yet. It needs `revisit` (`YYYY-MM-DD`, at most 366 days ahead), may not
  carry `evidence`, and is reported as a candidate, so a caught probe never
  reads as enforced. Its probes
  still run and must bite, but the exam is not sealed: a check nothing trusts
  must not be able to lock a later change. Once evidence exists, drop
  `candidate` and enforce it; when the date passes, prove.py fails until it is
  enforced or retired.
- `retired`: the rule no longer applies. Needs `"retiredOn": "YYYY-MM-DD"`
  (not in the future) and may name `"replacedBy": "<rule id>"`, which must
  exist. A retired rule keeps its id so an older ADR's `Rules:` line still
  resolves, and may not carry probes. It is listed as retired, never as caught.
  Retire a rule once its mistake can no longer happen; do not leave it enforced
  as decoration.
- `exceptions`: existing code the owner chose to keep; each needs a reason
  that points to an ADR, and an `expires` date (`YYYY-MM-DD`) the owner
  picks, at most 366 days ahead: a date in 2999 is a permanent exception
  nobody decided. prove.py fails once it has passed: fix the code, or renew it in a
  new ADR. It also fails when the path (a glob) matches nothing: the code
  was fixed or moved, and a stale exception would hide the next violation
  written there. The same holds for `units.at`, `units.shared`,
  `units.wiring` and `enforcer.at`: after a rename they match nothing and
  the rules that read them check an empty set (`units.at` is skipped while
  a template `sample` stands in for the first unit). An exception meant to stay forever has no
  `expires` and `"permanent": "docs/adr/0007-keep-legacy.md"` instead: that
  ADR file must exist and name the exception's path. A rule turned off has `notApplicable`, never a
  silent skip.
- `notApplicable` means the decision does not apply to this project (no
  tenants, no audit trail by design). A decision to have none ("no feature
  flags") is `notApplicable` with the ADR that says so; a decision to have
  something no check can see is `proseOnly`. `open` means it applies but is not
  decided yet; prove.py lists it as open, and the report names it. Never put
  an undecided topic under `notApplicable`.
- `deferred`: the decision is "not yet" — it applies, the owner chose to wait.
  Say what makes it due (a size, a second consumer), and give a `revisit`
  date (`YYYY-MM-DD`, at most 366 days ahead); prove.py fails once it passes,
  so the wait is decided again rather than forgotten. `proseOnly`: decided and
  recorded, but no check can see a violation, or it is set once in config
  (the stack, the database); say why, and give a `revisit` date the same way:
  a prose reason is renewed or enforced, never left forever. `revisit` is part
  of the seal: extending a wait re-opens `--verify`. Both are listed by
  prove.py under their own names, never as caught. A rule carries at most
  one of `notApplicable`, `deferred`, `proseOnly`, `candidate`, `retired` and
  `open`; `notApplicable`, `deferred`, `proseOnly` and `retired` may not carry
  probes (prove.py never runs them), while a candidate may: its exam is
  proven but not sealed. Probes on a turned-off rule
  make it look enforced. Every decision in an ADR
  has a rule entry: enforced, or one of these, or `open`. A decision that
  lives only in an ADR's prose is copied wrongly the first time it matters.
- `rules[].check`: optional, a command for this rule alone, used instead of
  the top-level `check` when proving it. For what is not a file in the tree,
  such as a commit message: the violation is a probe message file and the
  command lints it.
  ```json
  {"id": "commit-format", "statement": "Commit subjects are Conventional Commits in English.",
   "adr": "docs/adr/0008-git.md", "enforcer": {"tool": "commitlint", "at": ".commitlintrc.json"},
   "check": ["npx", "commitlint", "--edit", "zz_probe_msg"], "runs": ".husky/commit-msg",
   "violation": [{"path": "zz_probe_msg", "content": "added stuff\n"}],
   "legal": [{"path": "zz_probe_msg", "content": "feat: add stuff\n"}]}
  ```
  The hook or CI step that runs the same linter on real commits is what
  holds the rule; this command only proves the linter bites. `runs` names
  that hook or CI file, and prove.py fails the rule when it is missing. A
file is not enough when it needs the owner's yes to run (a hook path to
set, a CI workflow to adopt): until then the rule also carries `proposed`.
- Structure rules, present in every project unless `notApplicable`:
  `known-places` (a file outside unit, shared, wiring, migration and test
  places fails; root files, `docs/`, `.github/` and `.conventions/` are known
  places too), `unit-shape` (a folder inside a unit that its template lacks
  fails; the check reads the template's tree) and `no-cycles` (no import path
  returns to where it started; the enforcer is `dependency-cruiser`, `madge`,
  `import-linter` or the stack's equivalent). When `units.shared` is set,
  `shared-no-unit-import` is required too: shared code never imports a unit,
  or it becomes the one place every unit depends on and the boundary is gone.
  prove.py fails when one of these is missing from `rules.json`; a project
  that does not want it says `notApplicable` with the ADR that says why.
  ```json
  {"id": "known-places", "statement": "Every file lives in a unit, shared code, wiring, migrations or tests.",
   "adr": "docs/adr/0002-layout.md",
   "violation": [{"path": "internal/helpers/zz_probe.go", "content": "package helpers\n"}],
   "legal": [{"path": "services/tag/zz_probe.go", "content": "package tag\n"}]},
  {"id": "unit-shape", "statement": "A unit has only the folders its template has.",
   "adr": "docs/adr/0002-layout.md",
   "violation": [{"path": "services/tag/zz_probe/x.go", "content": "package zz_probe\n"}],
   "legal": [{"path": "services/tag/domain/zz_probe.go", "content": "package domain\n"}]},
  {"id": "no-cycles", "statement": "No import path returns to its start.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "dependency-cruiser", "version": "16.10.0", "docs": "https://github.com/sverweij/dependency-cruiser", "at": ".dependency-cruiser.js"},
   "violation": [[{"path": "services/a/zz_probe.go", "content": "package a\n\nimport _ \"example.com/shop/services/b\"\n"},
                  {"path": "services/b/zz_probe.go", "content": "package b\n\nimport _ \"example.com/shop/services/a\"\n"}]],
   "legal": [{"path": "services/a/zz_probe.go", "content": "package a\n\nimport _ \"example.com/shop/lib/httpx\"\n"}]},
  {"id": "shared-no-unit-import", "statement": "Shared code never imports a unit.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "eslint no-restricted-imports", "version": "9.17.0", "docs": "https://eslint.org/docs/latest/rules/no-restricted-imports", "at": "eslint.config.js"},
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
  {"id": "public-surface", "statement": "Another unit imports only a unit's entry file.",
   "adr": "docs/adr/0002-layout.md",
   "enforcer": {"tool": "dependency-cruiser", "version": "16.10.0", "docs": "https://github.com/sverweij/dependency-cruiser", "at": ".dependency-cruiser.js"},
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
  {"id": "domain-no-adapter-import", "statement": "The domain imports neither the adapters nor the database client.",
   "adr": "docs/adr/0003-hexagonal.md",
   "enforcer": {"tool": "import-linter", "version": "2.1", "docs": "https://import-linter.readthedocs.io/", "at": ".importlinter"},
   "violation": [{"path": "services/a/domain/zz_probe.go", "content": "package domain\n\nimport _ \"example.com/shop/services/a/adapters/postgres\"\n"}],
   "legal": [{"path": "services/a/domain/zz_probe.go", "content": "package domain\n\nimport _ \"example.com/shop/services/a/domain/money\"\n"}]}
  ```
  `unit-shape` reads the template's folders, not their contents: a template
  whose domain file imports the database teaches every new unit to do the
  same. The layer rule is what catches it, and its legal probe is the
  template's own file.
- `rules[].adr` must exist, and the ADR's `Rules:` line must list the rule
  id; the rule must point back. An accepted ADR with no `Rules:` line fails:
  name the ids it decides, or `Rules: none` with the reason (a domain
  decision no check holds). This is what stops an ADR that decides a shape
  from sitting beside an empty `rules.json` while `--verify` stays green.
- Bump `version` only when a key changes meaning.
