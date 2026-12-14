# Build the checks

The mechanics behind `govern` step 5: choosing what holds a rule, seeing it
fail, hooks, and the unit others copy. `correct` uses it too.

## Choose what holds it

Make the mistake impossible at the highest level that works, and stop there:

1. **Architecture**: one owner per piece of state, one supported way to do
   the task, internals hidden so the wrong import cannot compile.
2. **Types**: the bad state cannot be written (`OrderId`, not `string`).
3. **Lint or CI**: an error that names the file and what to use instead.
4. **Test**: the behaviour is locked where callers enter.
5. **Review**: a judgement no tool can make. Its row in the Rules table says
   `review`.

For levels 3 and 4, take the first that can catch the mistake:

1. a tool the project already runs (its linter, its test runner);
2. what the language or build already enforces (Go `internal/`, Gradle or
   SPM module dependencies, TypeScript project references, database schemas
   and grants); it needs no row and no code;
3. a maintained, widely used tool for this ecosystem (`tool-hints.md`); read
   its current docs first and write the config from those;
4. a short test in the project's own test runner, with no new dependency.

Some rules have no off-the-shelf tool anywhere (which module owns which
table, a tenant filter on every query, migration pairs); a short test is
normal for those. Otherwise a checker the project writes for itself is code
someone maintains: before writing one, name beside it the maintained tool it
replaces and the example that tool could not catch. A tool that is not
installed yet is never that reason: the row says `not yet: needs <tool>` and
the tool goes on the install list. Following imports by matching text is the
usual trap: a linter resolves paths, a script rarely does. Outside a setup the
owner chose with checks, a home-made checker needs the owner's yes; over about
60 lines it always does.

A good check:

- prints the offending file and what to do instead, and the rule's short name
  when the tool allows it. That message is where an agent learns the rule, so
  write it for someone who has read nothing else, and put the reason or the ADR
  number in a comment beside the check. Never wrap a compiler or a linter in a
  script only to print a name;
- runs in the one command CI already runs. That command runs every step and
  fails at the end, not `a && b && c`, includes the build, and gives tests a
  timeout. If there is no such command, add one and tell the owner;
- derives its lists from the code (every folder under the units' place, every
  table with a status column). A list of unit names goes stale with the next
  unit.

When much of the code already breaks a new rule, fail only on new breaches
(the linter's baseline or suppression file), and hand the old ones to
`refactor`.

## See it fail

A check nobody has seen fail may be checking nothing: a boundary rule that
matched text let `"../catalog/./products.ts"` through while CI was green. So
before a check counts as holding a rule:

1. Start from a clean tree (`git status`) with the check green. Already red is
   a finding about the code, not a reason to change the rule.
2. Take the examples the owner confirmed before the check existed: code it
   must refuse, at least one of them disguised (a re-export, a `./` in the
   path, a dynamic import, an alias), and code it must accept. After a real
   mistake, the mistake itself is the first example.
3. Plant each one alone, as a new file called `zz_probe` where it would really
   go, and run the project's whole check command, not only the one tool. A
   cycle needs two files; a behaviour needs the source file changed instead.
4. Each bad one must turn the check red **because of this rule**: the output
   names the file and the rule, not a missing import or a syntax error. The
   good one must stay green, or the check may be refusing everything.
5. Remove everything. `git status` is as it was in 1, and the check is green.

Something bad passed → fix the check, never the example. Work on one rule at
a time, so a failure has one cause. Put the red line in the commit message or
PR, so a reader sees the check bite without running it.

The rule's row, if it had one, goes: the check holds it now. Nothing of the
examples is kept, with one exception: a checker the project wrote for itself is
code, so it gets an ordinary test that feeds it the bad and the good example. A
maintained linter has its own tests.

See it fail again after a change that can silence a check: a major upgrade of
its tool, a moved unit or shared folder, a change to its config. Only the
rules that tool holds.

## Hooks

CI catches a violation after the agent has finished; the agent learns faster
when the check runs while it works. When the project uses Claude Code, offer
project hooks in `.claude/settings.json`, written from the current hooks docs:

- **after an edit** (`PostToolUse` on `Edit|Write` under the units' place):
  the check, or its quick part, when it runs in under ~30 s. It reports; it
  cannot undo the edit.
- **before the agent finishes** (`Stop`): the full check; a failure blocks
  the stop and hands the output back. Let a second stop through when the hook
  input says a stop hook is already active, so a check the agent cannot fix
  does not loop.
- **before an edit to the record** (`PreToolUse` on `Edit|Write`): refuse
  edits to `AGENTS.md`, `CLAUDE.md`, `docs/adr/`, and the config and test
  files that hold a rule, naming the govern skill as the way to change
  them (`grill` for a business-rule ADR). Agents have been seen switching a
  lint rule off to get green; CODEOWNERS catches that at review, this catches
  it as it is typed. While this skill itself is building the record, the
  owner turns the hook off or runs it in a session without it.

The same command runs in all three and in CI, so the agent never sees a
rule CI does not hold. Each hook needs the owner's yes; other agents still
rely on CI.

## The unit others copy

Every later unit copies one, so this is the strongest rule a project has. It
is a real unit, named on the "Copy a new one from" line of Structure. The
project's own check builds and tests it like any other code, so it cannot rot.

- **The project has units** → name the best one. If none shows everything a
  unit does here (each pack lists them under "The model unit shows"), name the
  closest and say in the same line what to take from elsewhere.
- **No code yet, or a pattern the owner chose that no unit has** → write one
  small example unit in the place units live, with one of each thing a unit
  does, tested and wired like a real one. Get its shape from the sources of
  setup step 1 and show the owner the layout first; where a source disagrees
  with the owner, the owner wins. Once a real unit shows the same things,
  point the line there and delete the example.
- **The project already keeps templates** (a generator, a template folder) →
  name that, and make sure the check compiles and tests them; many tools skip
  a dot folder (`tool-hints.md`).

Run the example's tests five times in a row: a flaky one makes every copy
flaky. Then read it against the ADRs. A unit that contradicts one (names,
column case, error codes) is copied faithfully into every later unit. A layer
folder with no file is a name, not a boundary: give each at least one.

## Structure rules

Consider these for every project. The ones it wants get a check, or a row
until they have one; one it turns down is named in the report, and needs no
record unless it passes `adr.md`.

| Name | Rule | An example it must refuse |
|---|---|---|
| `known-places` | Every file lives in a unit, shared code, wiring, migrations or tests. | a file in a new top folder |
| `unit-shape` | A unit has only the folders the model unit has. | a new folder inside a unit |
| `no-cycles` | No import path returns to its start. | two files importing each other |
| `shared-no-unit-import` | Shared code never imports a unit. | a shared file importing a unit |
| `public-surface` | Another unit is entered only through its entry file. | an import of an inner file |
| `layer-<name>` | What this layer may import, for a layered or hexagonal unit. | the domain importing the database client |

A layered unit gets one rule per layer, so a failure names the edge.
