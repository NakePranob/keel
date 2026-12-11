# Build the checks

This file is the mechanics behind `govern` step 5: choosing an enforcer,
shaping a probe, wiring hooks, and earning a template. Read it when you are
actually building checks, not before.

Before writing a rule, try to make the mistake impossible at a higher level,
first rung first and rule last:

1. **Architecture** — one owner per piece of state, one supported way to do
   the task, internals hidden so the wrong import cannot compile.
2. **Types** — make the bad state unrepresentable (`OrderId`, not `string`).
3. **Lint / CI** — a check whose error names the file, type or function to
   use instead.
4. **Test** — lock the behavior at a seam.
5. **Rule + probe** — only when the mistake is a convention no type or test
   can hold. Say in the ADR why the rungs above do not work.

If a higher rung removes the mistake, stop: a rule for something a type
already prevents is a rule that will rot. Rules are for mechanical
decisions; judgement calls belong in the reviewer's standards, not here.
A rule is enforced only once the owner accepts its ADR, which says what
called for it (a mistake, a reverted commit, a review comment, or a choice
made up front). Until then it is a `candidate`: its probes run, nothing is
sealed, and the first unit is not held to it.

For each rule, pick the enforcer by the first rung that can catch its
violation probes:

1. a tool the project already runs (its linter, its test runner);
2. what the language or build already enforces (Go `internal/`, Gradle or
   SPM module dependencies, TypeScript project references, database schemas
   and grants);
3. a maintained, widely used tool for this ecosystem — read its current docs
   first, write its config from those, record version and docs URL in
   `interview.md`;
4. a short test in the project's own test runner, with no new dependency.

Some rules have no off-the-shelf tool anywhere (which module owns which
table, a tenant filter on every query, migration pairs); a short test is
normal for those. A rule the compiler or build already holds (Go refuses
import cycles and imports of another tree's `internal/`) names that
enforcer and gets no code of its own: set `"enforcer": {"tool": "go
build", "names": "file"}` and its probe passes when the failure names the
probe file, since a compiler cannot print the rule id. Never wrap a compiler
or a maintained linter in a script only to re-print a rule id.

A checker the project writes for itself is code someone maintains. Before
writing one, name in `interview.md`, per rule, the maintained tools for that
rule and stack (`tool-hints.md`, the sources from step 1) and the probe each
could not catch; no such line, no home-made checker. A tool that is not
installed yet, or cannot be installed here, is never that reason: the rule
stays `candidate` with `enforcer.tool` naming it, and the tool goes on the
install list (`sources.md`). One over about 60
lines (a pilot on Go wrote 486 for seven rules) goes to the owner's yes
with the tool that would replace part of it. Every other check prints the
rule id and the offending file when it fails, so a failure leads back to the decision. The check command runs
every step and fails at the end, not `a && b && c`: a compiler that stops
first never prints a rule id, and the probe looks uncaught. It includes the
build, not only the type-check, and gives tests a timeout, so a hung test
fails instead of hanging CI. Wire it all into the one check command CI
already runs; if there is none, add one and tell the owner.

Every unit under `units.at` must be touched by an enforced rule: a probe
inside it, or a `covers` entry naming it. A rule that holds in every unit
(`known-places`, `unit-shape`, `no-cycles`, and `shared-no-unit-import`
when shared code exists) declares `covers: ["*"]`; a unit deliberately
outside the rules gets `units.exempt` with a reason. Without this, prove.py
fails the unit even when the check passes.

CI catches a violation after the agent has finished; the agent learns
faster when the check runs while it works, and it cannot loosen a rule it
is not allowed to edit. When the project uses Claude Code, offer project
hooks in `.claude/settings.json`, written from the current hooks docs:

- **after an edit** (`PostToolUse` on `Edit|Write` under `units.at`): the
  check, or its quick part, when it runs in under ~30 s. It reports; it
  cannot undo the edit.
- **before the agent finishes** (`Stop`): the full check; a failure blocks
  the stop and hands the output back, so the agent fixes it before saying
  it is done. Let a second stop through when the hook input says a stop
  hook is already active, so a check the agent cannot fix does not loop.
- **before an edit to the record** (`PreToolUse` on `Edit|Write`): refuse
  edits to `.conventions/`, `docs/adr/`, the enforcers' config files
  (`enforcer.at`), `AGENTS.md` and `CLAUDE.md`, naming the govern
  skill as the way to change them (`grill` for a business-rule ADR). Agents have been seen switching a lint
  rule off to get green; CODEOWNERS catches that at review, this catches
  it as it is typed. While this skill itself is building the record, the
  owner turns the hook off or runs it in a session without it.

The same command runs in all three and in CI, so the agent never sees a
rule CI does not hold. Each hook needs the owner's yes; other agents still
rely on CI.

A check that lists unit names or their tables (tables never deleted from,
modules that may call out) goes stale with the next unit; derive the list
from the code (every table with a status column, every folder under
`units.at`) instead.

Build one rule at a time: write its check, then run
`prove.py --root . --rule <id>` before starting the next. A failure then has
one cause; fixing several broken checks at once turns into guessing.

`unit-shape` reads the template, not a list in the check: each unit's folders
are compared with its template's, so changing the template changes the rule.

## Probes

A probe adds a file wherever it can. One that replaces an existing file
(wiring, a shared module) freezes a copy of it, and the copy breaks every
later unit that adds a line there; when a rule is about such a file, keep
the replacement to the smallest content that shows the rule. Replacing a file
in the template's `sample` copy is fine: it exists only in prove's scratch.
A rule about a folder or a missing file still names a file in its failure
(each file of the offending folder), since that is what prove looks for.

A cross-unit probe imports a file that exists in the tree (or that the probe
set adds), so the build fails on the rule, not on a missing file. If a probe
still cannot compile under the full check, give that rule its own `check`
(the enforcer alone) and a `runs` entry naming where the full check calls it
(`references/rules-format.md`); never edit the probe.

## Templates

Templates (`.conventions/templates/<name>/`) are the strongest rule keel
has: every later unit copies one. So a template is earned, not invented.
Copy the best real unit, trimmed to one of each thing it does, and record
where it came from in `templates[].from` (`unit`, `commit`, `checked`). When
no real unit fits — a project with no code, or a pattern the owner chose
that the code does not have yet — get its shape from the sources setup
step 1 recorded for that part (`references/sources.md`: an installed skill,
then the official docs a subagent reads, then a skill installed on the
owner's yes); for a pattern not looked up then, find its source the same
way now. What comes back is a proposal: show the owner
the layout, and where it disagrees with what the owner decided, the owner's
decision wins. Record `from: {"source": ..., "checked": ...}`. Sources often
show only the outer layout, rarely what goes inside a unit; for the part no
source covers, propose it, record `from: {"proposal": ...}`, put the
question in `proposed`, and keep the template unconfirmed until the owner
answers.

prove.py copies every template to its `sample` path, renames the
placeholder to that path's name, and runs the check with it placed. A
template that stops compiling, or keeps its placeholder in a path or a file,
fails CI even after real units exist. Keep `sample` forever; a check that
every unit is wired or registered exempts that path, which exists only in
prove's scratch. Write `<dir>.md` beside the template: what each folder
holds, what it may import, and the placeholder. A layer folder with no file,
or a layer rule whose legal probe is not inside that layer, fails: the
folder name is not the boundary.

A template is what every later unit copies, so it shows each kind of thing a
unit does here (the "Template shows" item in each pack), not only its file
layout: what it leaves out, each unit invents differently. Its tests run
it, not only compile it; while building it, run them five times in a row,
since a flaky template makes every copy flaky. Then read it against the ADRs:
a template that contradicts one (names, column case, error codes) is copied
faithfully into every unit, and shared code that does not do what an ADR
promises is patched by every unit's author.
From then on the template is the project's own; later units copy it, never
the source. Hints per ecosystem: `references/tool-hints.md`.
