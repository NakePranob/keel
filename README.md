<p align="center">
  <img src="assets/banner.svg" alt="keel: your coding agent builds every feature the way your project decided" width="100%">
</p>

Your coding agent builds every feature the way your project decided, not
the way it happened to see last.

> **Version 1.0.** Its current form has run only on small trial projects in
> TypeScript; earlier versions also ran on a few real ones, a Go module and a
> Python service. Expect gaps; reports from other stacks are welcome.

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
   which unit to copy and one check command. Each decision is written down in
   your repo. Your own linter, types and tests hold it in CI once a mistake
   or your decision calls for that (quick setup writes the rules first and
   builds each check the first time the rule is broken).
2. **Build from it.** New units are copied from the one you chose; changes follow
   how the unit already works. CI fails when anyone breaks a rule.
3. **Decide the rest when it comes up.** When a unit needs something nobody
   has decided, the agent asks you first if a wrong guess could not be put
   right later, and otherwise lists its choice for you at the end. Your answer
   becomes a rule.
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
   each with a worked example) and, when anyone outside that chat will need the
   answers, writes a spec: how it works, the rules, and what is not settled.
6. **Review, verify, and learn.** A big feature becomes tickets you confirm, in
   your issue tracker or under the spec; each diff is reviewed against the rules, the spec, and for bugs
   neither mentions; a finished feature is driven on the running app; and the same
   mistake twice becomes a rule, not a third fix.

Every feature goes through three, with a plan in between when it is big:

| Skill | When |
|---|---|
| `grill` | what the feature must do: a spec of numbered rules, each with an example you confirm |
| `tickets` | only for work that spans sessions or needs you mid-way: the spec cut into pieces you confirm |
| `build-unit` | build or change it, one failing test at a time; or fix a bug from a failing reproduction |
| `review` | check the diff against the rules and the spec, look for bugs, run it for real, and mark the spec built |

And six now and then:

| Skill | When |
|---|---|
| `govern` | once to set up how code is built (quick takes minutes), then one decision at a time |
| `correct` | the same mistake a second time, turned into a check |
| `refactor` | fix code that breaks a rule, merge duplicates, split what grew too big |
| `audit` | find what is wrong or has drifted in the whole codebase |
| `parallel` | from work already waiting, find what can be built at the same time, and run it on your word, one agent each |
| `tidy` | find worktrees, branches and open pull requests whose work has landed or was abandoned, and remove the ones you confirm |

You don't need to name the skill. "add a settings screen" picks `build-unit`
on its own, and `build-unit` opens `review` when it is done. It skips the
review only for a change it has already seen working in full, that nothing
else relies on, and that one later commit could put right; the report says so.

**Two ways in.** Plan first (`govern` once, then per feature `grill` →
`tickets` → `build-unit`), or start from damage: when the owner corrects the
same thing twice, `correct` builds the rule from the real mistake. `audit` is the sweep between the two.

Every question keel asks says what the code does today and gives options
with their costs and a recommendation:

```text
Q4. How do features talk to each other?
    Today: cart imports catalog/products.ts directly.
    a) Only through each feature's index.ts. Costs: one export per use.
    b) Anything goes. Costs: every feature can break every other.
    Recommended: a), and the existing cart import becomes the first fix.
```

## The record is three places

No config file, script or folder of keel's own: your linter, types and tests
do the checking, and the rest is Markdown where every agent already looks.

Where a decision goes depends on what happens when an agent gets it wrong:

| | Goes |
|---|---|
| the code already shows it | nowhere |
| a check catches it | the check, whose error says what to do instead |
| nothing would complain | one row in the Rules table of `AGENTS.md` |
| it takes more than a line to explain | its own file in `docs/`, with one line in `AGENTS.md` saying when to read it |

So `AGENTS.md`, which every session loads, stays short (about 150 lines at
most):

```markdown
| Rule | Why | Checked by |
|---|---|---|
| A new order status needs the owner's decision first | ADR 0004 | review |
| A list says why it is empty | users took a filter for lost data | review |
| A feature has only the folders catalog has | ADR 0002 | not yet: no one has broken it |
```

`review` means no tool can see it, so the `build-unit` and `review` skills read
it against the diff. `not yet` says plainly that nothing holds the rule today;
once a check does, the row goes.

`docs/adr/` keeps the reason for the few decisions that are expensive to
change, surprising, and had a real alternative, each accepted only by you: one
decision per file, one to three sentences. Nobody needs to read one to work
here. `QUESTIONS.md` has what still waits for your answer.

**Each fact has one home**, and everything else links to it. The code and its
tests say what the app does. A check or a row says what nobody may do. An ADR
says why. A spec says what a feature must do until it is built; after that it is
marked `built` and kept as a record. When a decision changes, its ADR is
rewritten whole and the old file deleted, so nothing in `docs/adr/` is half
true; git has the history.

## A check is seen failing before it counts

A check that has never failed may catch nothing. Before keel writes one, it
settles with you the code the check must refuse, including a disguised
version. Then it plants that code, runs your check, and removes it again.

In one run CI was green. The boundary check was a string match, and it missed
this:

```ts
export { findProduct } from "../catalog/./products.ts";
```

The check gets fixed, not the example. Once it resolves the path instead of
matching the string, it goes red, and only then does it count.
This is a step, not a system: nothing is stored, and nothing else has to be
kept in step. After a major upgrade of the linter, ask keel to see the checks
fail again.

What this cannot stop is a pull request that loosens a lint config on
purpose. The `review` skill looks for it, and CODEOWNERS on `AGENTS.md`,
`docs/adr/` and the lint config, with branch protection, is what holds it.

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
AGENTS.md            where things live, the rules no check catches, and the
                     order the skills run in
docs/adr/            why, for the few decisions that need a reason kept
QUESTIONS.md         what still waits for your answer
```

Bigger features add `docs/specs/` and, when the running app was checked,
`docs/verify/`. Later, `docs/refactor/` (one spec per refactor, in its PR) and
`docs/audit/` (audit summaries). A one-line `CLAUDE.md` (`@AGENTS.md`) is
added if you have none.

**When keel asks you.** At once when a wrong guess, once shipped, could not be
put right by a later commit: something would remain for people, in stored
data, or for anyone who came to rely on it. Everything else is asked together
at the end of the task. Busy? The agent goes ahead with its recommendations,
marks each one `proposed`, and lists the questions in `QUESTIONS.md`.

**What always waits for your yes:** changes to CI, Git hooks or agent
hooks, installing a skill (one yes per skill), opening an issue on your host,
and rewriting existing code. Code that
breaks a new rule can stay as a lint exception with a reason and an end date.

## Why not just AGENTS.md, or a lint rule?

- **AGENTS.md alone** is prose. The agent may skim it, and nothing fails
  when code ignores it. keel keeps it short: what a check can catch goes
  in the check, and what is left says plainly that nothing catches it.
- **A lint rule alone** (eslint-plugin-boundaries, dependency-cruiser,
  ArchUnit) can enforce a rule, but someone has to decide the rule, keep the
  config honest, and show that it actually fails. keel does the deciding
  with you, uses that tool, and sees the check fail before trusting it.
- **A template generator** gives you the first copy. keel copies a real unit
  your CI already builds, and the agent reads the decisions that unit can't
  show before changing one.
- **An AI reviewer on every PR** catches problems after they are written,
  every time. keel decides once and lets a deterministic check hold it.

## With other skills

keel covers the whole flow itself, from the first question about a feature
to the review of its diff; it does not hand a step to another workflow
skill set. Other skills serve as sources of stack knowledge only.

keel holds what your project decided; it carries no React, Go or database
know-how of its own. Before it asks how your code should be split, it looks
for a source for your stack: a skill you already have installed, then skills
it finds on [skills.sh](https://www.skills.sh/), then the official docs for
the versions in your manifest. It reads each skill first, says what it
overlaps with, and asks you about each one; a skill is installed in the
project only, never for your whole machine. The same happens when a feature
brings in a technology the project has not used. Each topic gets one source,
and `AGENTS.md` says that where a skill and your record disagree, the record
wins. A skill's advice becomes a rule only when you decide it, and is then
checked by your own linter like any other rule.

## Status

- **Tested on:** by the authors, mostly with earlier versions: a Node API,
  Next.js, a Nuxt + NestJS monorepo, and an existing Next.js + Supabase app.
- **Not yet tested in this form:** other languages (the skills are written for
  any stack and use the tools your project already runs), `correct` and
  `refactor`, `audit` beyond one small made-up repo, small mode with a real
  owner, the audit-to-issue flow on a live repository, the readiness pass
  on a real launch (its evals exist, `evals/audit-readiness*`).
- **No lock-in.** Everything lives in your repo as Markdown and your own
  lint and tests. Remove keel and CI still holds the rules.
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

The agent needs a shell; the audit also uses `python3`, and opens issues with
`gh` when it is available. keel is developed and tested on Claude Code. On
other agents the skills work the same, except the Claude Code hooks that
`govern` can install: they do nothing there, while the lint and CI checks
still hold. The `PreToolUse` hook is the only guard that stops an agent
editing the record while it works, and it exists in Claude Code only;
elsewhere, CI and branch protection are what hold it.

## Develop

```bash
claude --plugin-dir .                       # try it in one session
claude plugin validate . --strict
python3 skills/audit/scripts/test_scan.py
python3 tools/skill-size.py
python3 tools/trigger_matrix.py --fixture <project dir> --runs 1
python3 tools/stale-claims.py
```

CI runs all but the first and the trigger matrix on every push and pull
request (`.github/workflows/ci.yml`). Trigger evals need a real project:
`python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>`.
Behavioural evals need Claude Code 2.1.269+ and a model call:
`claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1`.

## License

[MIT](LICENSE). Parts of `grill`, `tickets`, `govern`, `review`, `correct` and
`build-unit` are adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) and
Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) (both
MIT): see [third-party notices](THIRD_PARTY_NOTICES.md).
