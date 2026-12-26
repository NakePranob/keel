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
   `review`, and the rule keeps two worked examples: a change the reviewer must
   refuse and one it must accept. A reviewer that answers either wrong shows the
   rule is worded loosely: fix the wording. Reports call these rules
   **advisory**, never enforced.

For levels 3 and 4, take the first that can catch the mistake:

1. a tool the project already runs (its linter, its test runner);
2. what the language or build already enforces (Go `internal/`, Gradle or
   SPM module dependencies, TypeScript project references, database schemas
   and grants); it needs no row and no code;
3. a maintained, widely used tool for this ecosystem; read
   its current docs first and `tool-hints.md` for known pitfalls and write the config from those;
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
  timeout. If there is no such command, add one and tell the owner. Slower than
  someone writing will wait for → name a quick part of it too (format, types,
  lint, the tests of what changed); the whole still runs before a merge;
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

Project hooks for Claude Code (`PostToolUse`, `Stop`, `PreToolUse`) live in
`references/hooks.md`. Read it only when setting up or updating
`.claude/settings.json`.

The model unit and the structure rules are in `structure-checks.md`.
