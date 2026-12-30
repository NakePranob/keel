<p align="center">
  <img src="assets/banner.jpg" alt="keel: your coding agent builds every feature the way your project decided" width="100%">
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#one-home-per-fact">The record</a> ·
  <a href="#checks-seen-failing">Seen failing</a> ·
  <a href="#status--scope">Status</a>
</p>

Your coding agent builds every feature the way your project **decided** — not the way it happened to see last.

- Same folder layout, error format, and module boundaries across every feature.
- Your own linter, types, and tests enforce what tools can catch — **seen failing before they count**.
- Plain Markdown (`AGENTS.md`, `docs/adr/`, `QUESTIONS.md`). Zero keel config files, zero lock-in.

> **v1.0 note:** Tested in its current form on small TypeScript trial projects (earlier versions also ran on Go and Python). Reports from other stacks are welcome.

---

## Install

> **Install the full suite together.** keel skills link to sibling folders (`../govern/references/...`, `../audit/references/...`). Keep all **11 skills** in the same directory with their `references/` and `scripts/` intact.

### 1. Claude Code (recommended)

```bash
claude plugin marketplace add NakePranob/keel
claude plugin install keel@keel
```

### 2. Local clone + `install.sh` (most reliable across agents)

No Node.js required. Uses **symlinks** by default so `git pull` updates every agent at once and avoids copy drift; pass `--copy` for team repos, Windows, or sandboxes that forbid symlinks.

```bash
git clone https://github.com/NakePranob/keel ~/keel
~/keel/install.sh <target>          # --link (default) | --copy | --force
```

Common targets (run `~/keel/install.sh --help` for the full list):

| Agent | Global target (every project) | Project target (this repo) | `AGENTS.md` note |
|---|---|---|---|
| Antigravity | `antigravity` → `~/.gemini/config/skills/` | `antigravity-project` → `.agents/skills/` | Reads `AGENTS.md` / `GEMINI.md` |
| Codex | `codex` → `~/.codex/skills/` *(or `agents` → `~/.agents/skills/`)* | `codex-project` → `.agents/skills/` | Reads `AGENTS.md` natively |
| Gemini CLI | `gemini` → `~/.gemini/skills/` *(or `gemini skills link ~/keel`)* | `gemini-project` → `.gemini/skills/` | Set `AGENTS.md` in `.gemini/settings.json` if needed |
| Claude Code | `claude` → `~/.claude/skills/` *(if not using plugin)* | `claude-project` → `.claude/skills/` | Needs `CLAUDE.md` with `@AGENTS.md` |
| Cursor | *Project-centric* | `cursor-project` → `.cursor/skills/` | Reads `AGENTS.md` / rules |
| GitHub Copilot | `copilot` → `~/.copilot/skills/` | `copilot-project` → `.github/skills/` | Reads repo instructions |

*Example (global Antigravity, symlinked):*

```bash
~/keel/install.sh antigravity --force
```

*Example (team repo, committed copy):*

```bash
~/keel/install.sh agents-project --copy
```

### 3. Quick install via `npx skills`

Requires Node.js 22.20+ and installs all 11 skills:

```bash
npx skills add NakePranob/keel --skill '*'
```

*Heads-up:* `npx skills` symlinks by default; if you install with `--copy`, check `git status` after `npx skills update` (some releases convert copied folders back into symlinks).

### Verify after install (and after any agent update)

Agent updates can change discovery paths or **silently skip** a skill whose frontmatter fails stricter checks. Confirm in 3 steps:

1. Run your agent's skill list command (e.g. `/skills list` in Gemini CLI) — confirm all **11 skills** appear: `audit`, `build-unit`, `correct`, `goal`, `govern`, `grill`, `parallel`, `refactor`, `review`, `tickets`, `tidy`.
2. Verify scripts work: `python3 <skills_dir>/audit/scripts/test_scan.py`
3. Confirm project rules load: ask `"what rules are in AGENTS.md?"`

**Requirements:** A shell for the agent. `audit` and `tidy` use `python3` (`audit` also uses `gh` to open issues when available). `govern` hooks exist on Claude Code only; elsewhere, CI and branch protection enforce the same checks.

---

## Quickstart

In your project, just ask (there is no separate `init` command: this is it):

```text
set up keel for this repo
```

1. **Confirm the structure.** keel reads your repo and summarizes your unit layout and conventions in one message for you to confirm or tweak.
2. **Quick or Small.** On an existing repo, **quick** writes `AGENTS.md` and builds each check the first time a rule is broken. Ask for **small** to agree on the core rules and build their checks right away.
3. **Build normally.** You never need to name a skill — say `"add a settings screen"` and keel runs `build-unit` (and opens `review` when done).

What lands in your repo:

```text
AGENTS.md        where things live, rules no check catches, skill order
docs/adr/        1–3 sentence reasons for costly, surprising decisions
QUESTIONS.md     decisions still waiting on your answer
```

*(Bigger features add `docs/specs/`, `docs/verify/`, `docs/refactor/`, or `docs/audit/`. A one-line `CLAUDE.md` containing `@AGENTS.md` is added if you have none.)*

---

## How it works

<p align="center">
  <img src="assets/workflow.jpg" alt="keel workflow: core feature loop (grill, tickets, build-unit, review) and supporting skills (govern, correct, refactor, audit, parallel, goal, tidy)" width="100%">
</p>

keel calls any repeated piece of your project a **unit** — an API module, a web route, a mobile screen, or a background job.

### Core feature loop

| Skill | What it does |
|---|---|
| `grill` | Interviews you on what a feature must do (who, rules, refusals, edge cases with examples) → writes a spec in `docs/specs/` |
| `tickets` | *Optional.* Cuts big multi-session work into ordered pieces you confirm |
| `build-unit` | Copies the canonical unit you chose; builds or fixes one failing test at a time |
| `review` | Checks the diff against rules, spec, and hidden bugs — then runs the real app to verify |

### When you need them

| Skill | When to use it |
|---|---|
| `govern` | Set up each part once (`quick` or `small`): conventions, and what it is built with; or record one decision later |
| `correct` | Same mistake happened twice → turn it into a check, not a third fix |
| `refactor` | Split oversized files, merge duplicates, or bring drifting code back in line |
| `audit` | Sweep the whole repo for drift, bugs, security issues, or launch readiness |
| `parallel` | Find independent waiting work and run it concurrently in separate worktrees with your yes |
| `goal` | Drain a settled ticket queue sequentially (1 commit per ticket, rollback on block) until done or blocked |
| `tidy` | Find finished or abandoned worktrees, branches, and PRs to remove with your yes |

Every question keel asks states what the code does today, compares options with their costs, and recommends one:

```text
Q4. How do features talk to each other?
    Today: cart imports catalog/products.ts directly.
    a) Only through each feature's index.ts. Costs: one export per use.
    b) Anything goes. Costs: every feature can break every other.
    Recommended: a), and the existing cart import becomes the first fix.
```

---

## One home per fact

<p align="center">
  <img src="assets/record.jpg" alt="Three places in your repo: deterministic checks in CI, AGENTS.md for un-checked rules, and docs/adr plus QUESTIONS.md" width="100%">
</p>

No duplicated docs. Every rule lives in the highest layer that can hold it:

| Situation | Where it goes |
|---|---|
| The code already shows it | Nowhere |
| A tool can catch it | Your linter, types, or tests (error says what to do instead) |
| No tool catches it yet | One row in `AGENTS.md` (`review` or `not yet`) |
| Needs more than a line | Its own file in `docs/`, linked from `AGENTS.md` |

```markdown
| Rule | Why | Checked by |
|---|---|---|
| A new order status needs the owner's decision first | ADR 0004 | review |
| A list says why it is empty | users took a filter for lost data | review |
| A feature has only the folders catalog has | ADR 0002 | not yet: no one has broken it |
```

When a decision changes, its ADR is rewritten whole and the old file is deleted — git keeps the history.

---

## Checks seen failing

<p align="center">
  <img src="assets/seen-failing.jpg" alt="Naive string-match rule misses a disguised import and stays falsely green; path-resolved rule catches it and turns CI red" width="100%">
</p>

A rule that has never failed might catch nothing. Before keel trusts a check, it plants a **disguised violation**, confirms CI goes red, and removes the probe.

What always waits for your explicit yes:
- Changes to CI, Git hooks, or agent hooks
- Installing an external stack skill (one yes per skill, project-only)
- Opening issues on your host or rewriting existing code

*(Busy? keel proceeds with its recommendation, marks it `proposed`, and logs open items in `QUESTIONS.md`. Decisions that can't be undone after shipping always pause for your answer first.)*

---

## Why not just…?

| Alternative | Gap | What keel adds |
|---|---|---|
| `AGENTS.md` alone | Prose agents can skim; nothing fails | Keeps it short; moves enforceable rules into real checks |
| Lint rule alone | Nobody proves the rule catches bypasses | Decides the rule with you and sees it fail before trusting it |
| Template generator | Only helps on day one | Copies a real unit your CI builds and tracks unwritten rules |
| AI PR reviewer | Catches the same mistake on every PR | Decides once and lets a deterministic check hold it forever |

**With other skills:** keel carries no framework know-how of its own. When it needs stack advice, it looks for installed skills, [skills.sh](https://www.skills.sh/), or official docs — your project's record always wins on conflict.

---

## Who it's for

**Good fit**
- Projects where no framework dictates structure (Next.js + Supabase, Express, Go services, custom monorepos)
- Teams where coding agents or new contributors write lots of code
- Codebases already showing the same thing done two ways

**Probably overkill**
- Throwaway prototypes or weekend scripts
- Strongly opinionated frameworks (Rails, Nx with generators) that the team already follows
- Teams that don't want to answer questions — keel records decisions, it doesn't invent them

---

## Status & Scope

- **Tested on:** Node API, Next.js, Nuxt + NestJS monorepo, and an existing Next.js + Supabase app (mostly earlier versions).
- **Not yet tested in v1.0:** Languages beyond TypeScript (skills are stack-agnostic), `correct`/`refactor` in the wild, `audit` beyond a small sample repo, `small` mode with a real owner, live audit-to-issue creation, and launch readiness on a real release (`evals/audit-readiness*` exist).
- **Out of scope:** Visual aesthetics (palette, typography, layout rhythm — token & UI primitive usage boundaries are in scope), deploy, infrastructure, monitoring setup (readiness reports if absent), and fixing security issues found by `audit`.
- **Zero lock-in:** Remove keel anytime and your checks and Markdown keep working. (Install the full `keel` skill suite together; skills link to sibling references.)

<details>
<summary>Develop &amp; run checks</summary>

```bash
claude --plugin-dir .                        # try locally in one session
claude plugin validate . --strict
python3 skills/audit/scripts/test_scan.py
python3 tools/skill-size.py
python3 tools/stale-claims.py
python3 tools/trigger_matrix.py --fixture <project dir> --runs 1
```

Trigger evals: `python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>`
Behavioural evals (Claude Code 2.1.269+): `claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1`

</details>

---

## License

[MIT](LICENSE). Parts of `grill`, `tickets`, `govern`, `review`, `correct`, and `build-unit` are adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) and Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) (both MIT) — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
