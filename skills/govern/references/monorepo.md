# Monorepo

Read this when one repository holds more than one app or package. The unit
rules do not change; the scope of each record does.

- **One record per package, one root record.** The root `AGENTS.md` holds only
  what is true everywhere: the check command, who may import whom across
  packages, the commit and review flow. Each package that has its own way of
  building units gets its own `AGENTS.md` (Structure, Rules). `build-unit`
  already reads the parent folders' `AGENTS.md`; the nearest one wins, and a
  child may add rules, never loosen the root's.
- **Boundaries between packages are the first rules.** Which package may import
  which, through what (its public entry or a published contract). Hold them with
  the workspace tool's own constraint where it has one, else the linter's
  import rules.
- **A shared contract has one source.** Where a type or schema is used by two
  packages, name the package that owns it and have the others import it, never
  copy it (`packs/common.md`, "Contract between halves").
- **Checks run per package.** The one check command takes the changed packages
  (and those that depend on them) when the repo's tooling can say which; if it
  cannot, run all and say so. A rule seen failing in one package says nothing
  about another: see it fail in each package that holds it.
- **A new app or package is a setup of its own**, with the packs for its stack,
  before its first unit is written. The root record, however whole, settles
  nothing that only this part raises.
- **Setup one package at a time.** Start with the package the owner works in;
  list the others under `Later` in `QUESTIONS.md`. Do not interview about
  packages nobody is touching.
- **Different stacks, different tools.** Each package takes the tool its own
  stack uses; do not push one linter across languages.
