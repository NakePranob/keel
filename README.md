<p align="center">
  <img src="assets/banner.svg" alt="keel: your coding agent builds every feature the way your project decided" width="100%">
</p>

Your coding agent builds every feature the way your project decided, not
the way it happened to see last.

<p align="center">
  <img src="assets/agent-demo.gif" alt="Three steps: keel asks whether an order can be deleted and records ADR 0003; asked to let customers cancel, the agent writes cancelOrder as a status change that refuses shipped orders and the check passes; prove.py shows each rule caught, open or prose only" width="100%">
  <br><sub>The code, check and prove results come from a real run on a sample shop.</sub>
</p>

> **Version 2.1.** Tested by its authors on a handful of TypeScript
> projects, one Go module and one Python service. Expect gaps; reports from other stacks are welcome.

## Sound familiar?

- You ask for a new feature and the agent writes it differently from the
  last one: another folder layout, another error format, another way to
  talk to the database.
- It imports another module's internals because nothing said not to.
- The same helper ends up written three times in three places.
- "Cancel an order" deletes the row, though the team agreed to keep history.
- The rules exist in your head, or in a doc the agent skimmed.
- There is a lint rule for it, but nobody has ever seen that rule fail.

## How it works

keel calls a feature a *unit*: whatever your project repeats, such as an API
module, a web route, a mobile screen or a background job.

1. **Agree a small core.** What a unit is, where it lives, who may use whom,
   one template and one check command. Each decision is written down in
   your repo; a check that runs in CI holds it once a mistake or your
   decision calls for one (quick setup writes the rules first and builds
   each check the first time the rule is broken).
2. **Build from it.** New units are copied from the template; changes follow
   how the unit already works. CI fails when anyone breaks a rule.
3. **Decide the rest when it comes up.** The first time a unit needs
   something nobody has decided (deleting data, money, a new error shape),
   the agent asks you instead of guessing, and the answer becomes a rule
   with a check.
4. **Catch drift.** An audit finds where the code has started doing one
   thing two ways and turns each finding into an issue to fix or decide.
   Before a launch, ask "are we ready for production?" and the audit also
   checks what is costly to get wrong: secrets in history, routes with no
   access check, migrations that destroy data, money in floating point,
   retries that act twice, vulnerable dependencies, and whether errors,
   health and rollback are in place. Every topic is passed, a finding, or
   not checked with the reason.
5. **Decide each feature before it is built.** keel questions you about
   what a feature must do (who, the rules, what is refused, the edge cases,
   each with a worked example) and writes the answers where the spec and
   the tests use them.
6. **Review, verify, and learn.** A decided feature becomes a spec and
   tickets you confirm; each diff is reviewed against the rules, the spec, and what it
   could break; a finished
   feature is driven on the running app; and the same mistake twice becomes
   a rule, not a third fix.

Every feature goes through three, with a plan in between when it is big:

| Skill | When |
|---|---|
| `grill` | what the feature must do: numbered rules, each with an example you confirm |
| `spec` | only for work that spans sessions or needs you mid-way: a short table of tickets you confirm |
| `build-unit` | build or change it, one failing test at a time; or fix a bug from a failing reproduction |
| `review` | check the diff against the rules and the feature file, and run it for real |

And four now and then:

| Skill | When |
|---|---|
| `govern` | once to set up how code is built (quick takes minutes), then one decision at a time; also re-proves the checks |
| `correct` | the same mistake a second time, turned into a check |
| `refactor` | fix code that breaks a rule, merge duplicates, split what grew too big |
| `audit` | find where the code has drifted |

You don't need to name the skill. "add a settings screen" picks `build-unit`
on its own.

**Two ways in.** Plan first (`govern` once, then per feature `grill` →
`spec` → `build-unit`), or start
from damage: when the owner corrects the same thing twice, `correct` builds
the rule from the real mistake. `audit` is the sweep between the two.

Every question keel asks says what the code does today and gives options
with their costs and a recommendation:

```text
Q4. How do features talk to each other?
    Today: cart imports catalog/products.ts directly.
    a) Only through each feature's index.ts. Costs: one export per use.
    b) Anything goes. Costs: every feature can break every other.
    Recommended: a), and the existing cart import becomes the first fix.
```

## Every check is proven

A check that has never failed may catch nothing. Before keel writes any
check, it fixes the violations the check must catch, including disguised
ones. Then it plants each violation in a scratch copy of the project and
runs your check against it.

Here CI was green. The boundary check was a string match, and it missed this:

```ts
// src/features/cart/zz_probe2.ts
export { findProduct } from "../catalog/./products.ts";
```

<p align="center">
  <img src="assets/prove-demo.gif" alt="prove.py run: feature-public-api fails because zz_probe2.ts passed the check; after the check is fixed, every rule is caught" width="100%">
</p>

The check gets fixed, not the probe. Once the boundary check resolves the
path instead of matching the string, the same run catches it.

A rule is enforced only once you accept its ADR, which says what called for
it: a mistake that happened, or a choice you made up front. A rule the agent
recommends is a `candidate`: its probes run, but nothing is sealed and no
unit is held to it. A structure rule you do not want,
or a check you chose to wait for, is `off` with the reason. A decision no tool
can see is not a rule at all: it stays in its ADR on a `Not checked:` line,
which `build-unit` and `review` read against the diff.

Put `prove.py --verify` in CI on every push (it compares seals and takes
seconds) and `--verify --full` nightly (it re-plants every probe: one full
check run each), and a rule that is added, dropped or stops being caught
shows up in review:

```yaml
# .github/workflows/ci.yml in your project
on: { push: { branches: [main] }, pull_request: {} }
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: <make check | npm run check | ./gradlew check>
      - run: python3 .conventions/prove.py --verify --root .
      # nightly, not per push: python3 .conventions/prove.py --verify --full --root .
```

`coverage.json` is sealed to each rule's
exam — its text, check, enforcer config, probes and exceptions — so editing
one of those shows in the same diff, and `--verify` prints the command that
re-seals it. A date that passes (a revisit, an exception's expiry) prints a
warning and never turns CI red. What it cannot stop is a single PR that edits a
rule, its probes and `coverage.json` together: that is what CODEOWNERS on
`.conventions/` (templates and their manifests included) and branch
protection are for. It also fails on exceptions
past their expiry date, rules that point at folders that no longer exist, and
enforced rules whose decision nobody signed.

Templates get the same treatment. prove.py copies each one to its `sample`
path, renames the placeholder the way build-unit does, and runs the check with
it placed — so a template that stops compiling, or keeps its old name in a
path, fails CI even after real units exist. A new template also gets `from`
(the unit or source it came from, and when it was last compared) and a
`<dir>.md` saying what each folder holds and what it may import. Without
that, `unit-shape` would make a wrong template the norm: it compares every
unit to the template, not to a decision.

## Who it's for

**A good fit:**
- projects where no framework settles the structure for you (Next.js with
  Supabase, Express, Go services, a monorepo of your own design);
- teams where agents, or people new to the code, write much of it;
- codebases that already show the same thing done two ways.

**Probably not worth it:**
- a throwaway prototype or a weekend script;
- a project whose framework already decides layout and boundaries (Rails,
  an Nx workspace with generators) and whose team follows it;
- teams that will not answer questions about how the code should be built:
  keel records decisions, it does not make them for you.

## Quickstart

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

Then, in your project:

```text
you: set up conventions for this repo
```

**What the first session does.** The agent reads your code and states the
structure in one message for you to confirm or correct. On a project that
already has code that is the whole session (**quick**): it writes
`AGENTS.md` with the order the skills run in, and builds a check only when
a rule is first broken. Ask for **small** and it also asks what the first
unit cannot be built without and builds those checks now. Everything
else (errors, money, time, auth) is decided the first time a unit needs it.
Small mode has not
been timed with a real owner yet; on an existing Next.js + Supabase app it
recorded three structure rules and left 8 questions.

**What lands in your repo:**

```text
docs/adr/            one short decision record per choice
.conventions/
  rules.json         every rule, the decision behind it, what checks it
  templates/         the unit everyone copies, built and tested in CI
QUESTIONS.md         what still waits for your answer
AGENTS.md            what any agent must read before touching code
```

Later, `docs/refactor/` (one spec per refactor, in its PR) and
`docs/audit/` (audit summaries). A one-line `CLAUDE.md` (`@AGENTS.md`) is
added if you have none.

A new `rules.json` lists `known-places`, `unit-shape` and `no-cycles`
(plus `shared-no-unit-import` once you have a shared folder); a project
that does not want one turns it `off` and says why. Every accepted ADR
carries a `Rules:` line naming the rule it decided, so an ADR cannot
decide a shape that no check holds. In a project that came before keel these
are notes in a proving run, not failures.

**When keel asks you.** At once when a wrong guess would mean tearing work
out later: money, deleting data, permissions, a database schema, a public
contract. Everything else is asked together at the end of the task. Busy?
The agent goes ahead with its recommendations, marks each one `proposed`,
and lists the questions in `QUESTIONS.md`.

**What always waits for your yes:** changes to CI, Git hooks or agent
hooks, opening an issue on your host, and rewriting existing code. Code that
breaks a new rule can stay as an exception with an expiry date.

## Why not just AGENTS.md, or a lint rule?

- **AGENTS.md alone** is prose. The agent may skim it, and nothing fails
  when code ignores it. keel still writes one, and each rule in it gets a
  proven check once it is enforced; until then the record says plainly that
  it is not checked.
- **A lint rule alone** (eslint-plugin-boundaries, dependency-cruiser,
  ArchUnit) can enforce a rule, but someone has to decide the rule, keep the
  config honest, and show that it actually fails. keel does the deciding
  with you, uses that tool when it fits, and proves the check fails.
- **A template generator** gives you the first copy. keel keeps the template
  building in CI, and the agent reads the decisions the template can't show
  before changing a unit.
- **An AI reviewer on every PR** catches problems after they are written,
  every time. keel decides once and lets a deterministic check hold it.

## With other skills

keel covers the whole flow itself, from the first question about a feature
to the review of its diff; it does not hand a step to another workflow
skill set. Other skills serve as sources of stack knowledge only.

keel holds what your project decided; it carries no React, Go or database
know-how of its own. Before it asks how your code should be split, it looks
for a source for your stack: a skill you already have installed, otherwise a
subagent that reads the official docs for the versions in your manifest. It
offers to install a skill only if you want one, says what it overlaps with,
and reads it first. Each topic gets one source, and `AGENTS.md` says that
where a skill and your `.conventions/` disagree, your record wins. A skill's
advice becomes a rule only when you decide it, and is then checked by your
own linter like any other rule.

## Status

- **Tested on:** TypeScript projects, all run by the authors: a Node API,
  Next.js, a Nuxt + NestJS monorepo, and an existing Next.js + Supabase app.
- **Not yet tested:** other languages (the skills are written for any stack
  and use the tools your project already runs), small mode with a real
  owner, the audit-to-issue flow on a live repository, the readiness pass
  on a real launch (its evals exist, `evals/audit-readiness*`).
- **No lock-in.** Everything lives in your repo as ADRs, JSON, templates and
  checks. Remove keel and CI still enforces the rules.
- **Out of scope:** visual design, deploy, infrastructure, setting up
  monitoring (the readiness pass reports its absence), and fixing security
  issues the audit finds. keel names what's missing and
  leaves those to you. Business rules are decided with you in `grill`;
  keel does not invent them.

## Install

**Claude Code** (installs as a plugin):

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

**Any other agent** reads the same [Agent Skills](https://agentskills.io)
folders. The quickest way:

```bash
npx skills add NakePranob/keel
```

Or copy the skills yourself. Get them once:

```bash
git clone https://github.com/NakePranob/keel ~/keel
```

Then, from your project's root, copy them where your agent looks:

| Agent | This project | Every project |
|---|---|---|
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

For example, Codex in this project:

```bash
mkdir -p .agents/skills && cp -R ~/keel/skills/* .agents/skills/
```

Gemini CLI can link instead of copy, so `git pull` in `~/keel` updates it:

```bash
gemini skills link ~/keel
```

These paths change between releases; if a skill does not show up, check your
agent's skills docs. In Gemini CLI, run `/skills list` to see what it found.

The agent needs a shell and `python3`; the audit opens issues with `gh` when
it is available. keel is developed and tested on Claude Code. On other agents
the skills work the same, except the Claude Code hooks that `govern` can
install: they do nothing there, while the lint and CI checks still hold. The
`PreToolUse` hook is the only guard that stops an agent editing the record
while it works, and it exists in Claude Code only; elsewhere, CI and branch
protection are what hold `.conventions/`.

## Upgrading from 2.0

- The `brief` skill is gone. In `AGENTS.md`, replace the two lines that name
  it with the "Start a session" line in
  `skills/govern/references/record.md`.
- `govern` has no full setup. Quick and small stay; other topics are decided
  one at a time when a unit needs them.
- A decision no tool can see is no longer a rule. Move each `off` rule whose
  reason is "no check can see it" to a `Not checked:` line in its ADR, delete
  the entry, and run `prove.py` once to re-seal. Leaving them as they are
  still passes.
- `prove.py` fails only on a record that is wrong. What would merely improve it
  (a unit no rule touches, a missing structure rule, a template with no
  `from`, `sample` or `<dir>.md`, an ADR with no `Rules:` line) prints as NOTE
  in a proving run and never in `--verify`. A rule id may be the tool's own
  name (`fsd/public-api`). Copy the new `prove.py` over
  `.conventions/prove.py`.
- `build-unit` works one test at a time and has a guide for hard bugs. Nothing
  to change in your project.

## Upgrading from 1.0

Two renames, two merges, one new skill and a new `rules.json` format; the
old names are gone.

- `rules.json` is version 2. Every rule has a `status`: `enforced`,
  `candidate` or `off`. Enforced needs its ADR accepted by you
  (`Decided-by:`); `evidence` is gone, and the mistake goes into the ADR's
  text. `deferred` becomes `off` with a reason; `proseOnly` becomes a
  `Not checked:` line in its ADR; `notApplicable` is `off` for a structure
  rule and deleted otherwise; `open` becomes a `candidate` with `proposed`; a retired rule is
  deleted and its ADR superseded. The table in
  `skills/govern/references/rules-format.md` maps each key. Copy the new
  `prove.py` over `.conventions/prove.py`, rewrite `rules.json`, and run it
  once to re-seal; it refuses a version 1 file and names any old key left.

- `conventions` is now `govern`: it decides how code is built and keeps it
  checked. "set up conventions" still reaches it, and `.conventions/` keeps
  its name. Replace "the conventions skill" with "the govern skill" in your
  `AGENTS.md` and in any hook message keel installed.
- New `grill` decides what a feature must do before it is planned. It owns
  `GLOSSARY.md` and business-rule ADRs, and writes a feature file in
  `docs/specs/` that `spec` continues. A spec written before 2.0 keeps
  working; new ones use the new two-part file.
- `spec` is now optional: used when work spans sessions or needs you
  mid-way. It adds a short ticket table under the feature file, marks each
  ticket `agent` or `owner`, asks you to confirm the cut, and publishes
  tickets to your tracker only when you ask.
- `build-unit` writes failing tests from the acceptance criteria before the
  code, for new units and changes too, not only bugs.
- `prove` is now part of `govern` (its script moved to
  `skills/govern/scripts/prove.py`); "re-prove the checks" reaches govern.
  A project's `.conventions/prove.py` copy is unaffected.
- `verify` is now part of `review`, which runs the feature when a user can
  see the change. Replace "the verify skill" and "the prove skill" lines in
  `AGENTS.md` with the guidance in `skills/govern/references/record.md`.
- `govern` has a **quick** setup for a project that already has code: it
  confirms the structure in one message and writes `AGENTS.md` with the
  Flows, building no check until a rule is broken (then `correct` builds
  it).

`add-unit` and `change-unit` are now one skill, `build-unit`, which also
fixes a one-off bug from a failing reproduction (before, no skill took a
first-time bug).

- In each `AGENTS.md` keel wrote, replace the two lines "Add a unit: the
  add-unit skill." and "Change a unit, even slightly: the change-unit
  skill." with "Add a unit, change one even slightly, or fix a bug in one:
  the build-unit skill." (`/keel:build-unit` in Claude Code).
- Add the "Flows" block from `skills/govern/references/record.md` to
  `AGENTS.md` (or ask `govern` to): which skills run in which order,
  with the branches for small changes, bugs and multi-session work.
- Nothing in `.conventions/` changes.
- `govern` now looks up a source for your stack (an installed skill,
  else the official docs) before it asks how code is split, and lists the
  skills it relies on in `AGENTS.md` "Read first".

## Upgrading from 0.4

keel 1.0 adds six skills: `spec`, `prove`, `review`, `correct`, `verify`
and `brief`. Nothing in `.conventions/` has to change; the new skills read
the same record.

- `prove.py` now lives in `skills/prove/scripts/` (2.0 moved it to
  `skills/govern/scripts/`; it was
  `skills/conventions/scripts/`). A project's copy at `.conventions/prove.py`
  keeps working; copy the new file over it when you upgrade and run it once
  to re-seal.
- Rule ids are checked as unique kebab-case now. Two rules sharing an id, or
  an id with spaces or capitals, fails the next prove run; rename the id in
  `rules.json` and the ADR's `Rules:` line together.
- Skill names are unchanged in 1.0. The proposed renames (`shape`,
  `new-unit`, `edit-unit`, `reshape`) wait for the trigger matrix to show a
  routing gain; no old name has been removed.

## Upgrading from 0.3

Copy the new `prove.py` over `.conventions/prove.py`, run it once, and fix
what it reports before you commit the new `coverage.json`:

- Every enforced rule now needs `evidence`: the incident, commit, review or
  test that called for it, with a date. `{"kind": "commit", "ref": "a1b2c3d",
  "date": "2026-11-01"}`. A rule with no such mistake is a `candidate` with a
  `revisit` date (at most 366 days ahead), not an enforced rule. A `test`
  evidence ref must be a path that exists.
- A `proseOnly` rule needs a `revisit` date, like `deferred`: a prose reason
  is renewed or enforced, never left forever.
- A rule that no longer applies is `retired` with a `retiredOn` date and, if
  one took over, `replacedBy`. A retired rule may not keep probes; a candidate
  may, but its exam is not sealed until it has evidence.
- Evidence, `deferred`/`proseOnly` with their `revisit` dates, `retired`,
  `retiredOn` and `replacedBy` are sealed: changing one
  fails `--verify` until a fresh prove run re-seals it. A candidate's exam is
  not sealed until it has evidence.
- A `commit` evidence ref must exist in this repository's history (checked with
  `git cat-file`); use `incident`, `review` or `test` for evidence from elsewhere.
  A shallow CI checkout cannot see older commits, so prove.py skips that check
  there; set `fetch-depth: 0` on `actions/checkout` to verify them in CI.

## Upgrading from 0.2

Copy the new `prove.py` over `.conventions/prove.py`, run it once, and fix
what it reports before you commit the new `coverage.json`:

- Every unit that `units.at` matches must be touched by an enforced rule: a
  probe inside it, or a `covers` entry naming it. A rule that holds in every
  unit (`known-places`, `unit-shape`, `no-cycles`) gets `"covers": ["*"]`.
  A unit deliberately outside the rules needs `units.exempt` with a reason.
- A failing rule now prints its `statement` and the ADR that decided it, so
  an agent can act without opening the record first.

## Upgrading from 0.1

Copy the new `prove.py` over `.conventions/prove.py`, run it once, and fix
what it reports before you commit the new `coverage.json`:

- `coverage.json` now carries a seal per rule; `--verify` fails with
  "has no seals" until one plain run writes them.
- `no-cycles` is required, and `shared-no-unit-import` when `units.shared`
  is set: add each, or mark it `notApplicable` with the ADR that says why.
- An accepted ADR needs a `Rules:` line naming its rule ids (or `none`),
  and each rule's ADR must list it.
- An exception needs a `reason` and an `expires` at most 366 days ahead, or
  `"permanent"`: an ADR file that names its path.
- A `deferred` rule needs a `revisit` date; a `notApplicable`, `deferred`
  or `proseOnly` rule may not keep probes.
- A template with layer folders needs `units.layers` and one
  `layer-<name>` rule per layer, or `"layers": []`.
- A template needs `from` (the unit or source, with the date it was last
  compared), a `sample` path kept after the first real unit, a `<dir>.md`
  manifest naming every layer and the placeholder, and a placeholder of
  three characters or more. Its layer folders must hold a file, and each
  layer rule's legal probe must be inside that layer.
- `coverage.json` gains template results; run prove.py once and commit them.
- A check run is killed after `timeout` seconds (default 900).

## Develop

```bash
claude --plugin-dir .                       # try it in one session
claude plugin validate . --strict
python3 skills/govern/scripts/test_prove.py
python3 skills/audit/scripts/test_scan.py
python3 tools/skill-size.py
python3 tools/trigger_matrix.py --fixture <project dir> --runs 1
python3 tools/stale-claims.py
```

CI runs these on every push and pull request
(`.github/workflows/ci.yml`). Trigger evals need a real project:
`python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>`.
Behavioural evals need Claude Code 2.1.269+ and a model call:
`claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1`.

## License

[MIT](LICENSE)
