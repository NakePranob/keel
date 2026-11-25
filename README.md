<p align="center">
  <img src="assets/banner.svg" alt="keel: your coding agent builds every feature the way your project decided" width="100%">
</p>

Your coding agent builds every feature the way your project decided, not
the way it happened to see last.

<p align="center">
  <img src="assets/agent-demo.gif" alt="Three steps: keel asks whether an order can be deleted and records ADR 0003; asked to let customers cancel, the agent writes cancelOrder as a status change that refuses shipped orders and the check passes; prove.py shows each rule caught, open or prose only" width="100%">
  <br><sub>The code, check and prove results come from a real run on a sample shop.</sub>
</p>

## Sound familiar?

- You ask for a new feature and the agent writes it differently from the
  last one: another folder layout, another error format, another way to
  talk to the database.
- It imports another module's internals because nothing said not to.
- "Cancel an order" deletes the row, though the team agreed to keep history.
- The rules exist in your head, or in a doc the agent skimmed.
- There is a lint rule for it, but nobody has ever seen that rule fail.

## What keel does

You agree on how the project is built, starting small. keel writes each
decision down inside your repo and turns it into a check that runs in CI.
After that, the agent copies a template for new features and stays within
the rules, and CI fails when anyone breaks one. Decisions nobody has made
yet are asked the first time a feature needs them, and an audit finds where
the code has started doing one thing two ways.

keel calls a feature a *unit*: whatever your project repeats, such as an API
module, a web route, a mobile screen or a background job.

```text
you: set up conventions for this repo
```

The agent reads your code, confirms the structure with you in one message,
and by default starts **small**: what a unit is, where it lives, who may use
whom, the check command and one template. (Ask for **full** and it goes
through every topic up front.) Each question says what the code does today
and gives options with their trade-offs and a recommendation:

```text
Q4. How do features talk to each other?
    Today: cart imports catalog/products.ts directly.
    a) Only through each feature's index.ts. Costs: one export per use.
    b) Anything goes. Costs: every feature can break every other.
    Recommended: a), and the existing cart import becomes the first fix.
```

When it's done, your repo has:

```text
docs/adr/            one short decision record per choice
.conventions/
  rules.json         every rule, the decision behind it, what checks it
  templates/         the feature everyone copies, built and tested in CI
QUESTIONS.md         what still waits for your answer
AGENTS.md            what any agent must read before touching code
```

From then on:

```text
you: add a wishlist
```

The agent copies the template, renames it, fills it in, and runs your
check. It doesn't write the feature from memory.

```text
you: customers can cancel an order unless it has shipped
```

The agent first reads the decision that orders keep history. So cancel sets
`status = cancelled` and doesn't delete the row, and a shipped order is
refused. If a change needs something the project hasn't decided yet, the
agent asks you instead of guessing: at once when a wrong guess is costly
(money, deleting data, permissions, a schema), otherwise together at the end
of the task. Each answer becomes an ADR and a proven check, so the rules grow
from what the code actually needs.

## When the code drifts

```text
you: audit this repo
```

The agent reads the whole repo without changing it: your check, the files
that change most in git history, duplicates and dead code, and topics the
code handles two ways. Each finding becomes tracked work, opened as an issue
on your yes (or a file in `docs/issues/` without `gh`):

```text
security  admin role decided four ways, one of them from localStorage
refactor  12 helpers copied in main and gallery; lib/portfolio.ts exists
decision  pages call Supabase directly in 5 places, through lib/ elsewhere
backlog   3 unused components, planning notes committed in app/
```

A `refactor` issue goes to the refactor skill: it writes a spec in the same
PR, pins today's behaviour with tests (and sees each one fail once), then
changes the code in small steps that each pass the check. A `decision`
issue becomes one question, one ADR and one check. Security issues go to
you or a security review; keel does not fix them.

## Quickstart

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

Then, in your project:

```text
you: set up conventions for this repo
```

Other agents and details: [Install](#install).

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

Put `prove.py --verify` in CI, and any change that loosens a rule shows up
in review.

## Why not just AGENTS.md, or a lint rule?

- **AGENTS.md alone** is prose. The agent may skim it, and nothing fails
  when code ignores it. keel still writes one, but every rule in it also has
  a check.
- **A lint rule alone** (eslint-plugin-boundaries, dependency-cruiser,
  ArchUnit) can enforce a rule, but someone has to decide the rule, keep the
  config honest, and show that it actually fails. keel does the deciding
  with you, uses that tool when it fits, and proves the check fails.
- **A template generator** gives you the first copy. keel keeps the template
  building in CI, and the agent reads the decisions the template can't show
  before changing a unit.

## Good to know

- **Early.** Version 0.1. The skills change as runs turn up gaps. Issues
  and reports from other stacks are welcome.
- **What it writes.** Only files in your repo: the ones listed above, the
  checks, refactor specs (`docs/refactor/`), audit reports (`docs/audit/`),
  and a one-line `CLAUDE.md` (`@AGENTS.md`) if you have none. Any change to
  CI, Git hooks or agent hooks, and every issue it would open, waits for
  your yes.
- **Any stack.** keel knows no language or framework. Checks use the tools
  your project already runs (its linter, its tests, its compiler), and add a
  new tool only when those can't catch the rule. Tested on TypeScript
  projects: a Node API, Next.js, a Nuxt + NestJS monorepo, and an existing
  Next.js + Supabase app.
- **No lock-in.** Everything lives in your repo as ADRs, JSON, templates and
  checks. Remove keel and CI still enforces the rules.
- **Existing code is safe.** Code that breaks a new rule can be recorded as
  an exception, with an expiry date. Nothing gets rewritten unless you say
  so; when you do, the refactor skill changes it without changing behaviour.
- **Busy owner?** The agent goes ahead with its recommendations, marks each
  one `proposed`, and lists the questions in `QUESTIONS.md` for later.
- **Time.** Full mode asks around 20 questions and took 30–50 minutes in
  our runs. Small mode on an existing Next.js + Supabase app recorded three
  structure rules and left 8 questions for the owner. Adding or changing a
  feature takes as long as it normally does.
- **Out of scope:** business rules, visual design, deploy, infrastructure,
  monitoring. keel names what's missing and leaves the decisions to you.

## Install

Claude Code:

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

Codex, Gemini CLI, GitHub Copilot, Cursor, or any agent that reads
[Agent Skills](https://agentskills.io):

```bash
npx skills add NakePranob/keel
```

The agent needs a shell and `python3`. keel is developed and tested on
Claude Code; other agents read the same skill files.

| Skill | When |
|---|---|
| `conventions` | once per project (small: just what the first unit needs), then one point at a time as units need it |
| `add-unit` | a new feature, module, page, screen or job |
| `change-unit` | any change to an existing one, however small |
| `audit` | read the whole repo for drift; each finding becomes an issue (refactor, decision, security or backlog), opened on your yes |
| `refactor` | fix code that breaks a rule, merge duplicates into shared code, split what grew too big; behaviour stays the same |

You don't need to name the skill. "add a settings screen" picks `add-unit`
on its own.

## Develop

```bash
claude --plugin-dir .                       # try it in one session
claude plugin validate . --strict
python3 skills/conventions/scripts/test_prove.py
```

## License

[MIT](LICENSE)
