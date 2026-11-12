# keel

A Claude Code plugin that keeps any codebase built one way. The skills hold
the procedure only — what to ask, how to record, how to prove. What a project
decided lives in that project (`.conventions/rules.json`, `docs/adr/`, its
templates and its own checks) and CI enforces it. No skill knows a language,
framework or tool in advance.

| Skill | Use it to |
|---|---|
| `/keel:conventions` | agree with the owner what a unit is, its boundaries and shared contracts; record them; build checks with the project's own tools; prove each one fails on a real violation |
| `/keel:add-unit` | add a module, route, screen or job by copying the project's template |
| `/keel:change-unit` | change an existing unit the way it already works |

`skills/conventions/scripts/prove.py` is the one fixed tool: it writes each
rule's violation and legal examples into a scratch copy, runs the project's
check command, and fails unless violations fail and legal files pass.

Domain terms and product decisions come from grill-with-docs /
domain-modeling (`CONTEXT.md`, `docs/adr/`) when present; conventions reads
them and writes ADRs to the same log.

## Install

```bash
claude plugin marketplace add ~/Develop/keel
claude plugin install keel@keel
```

## Develop

```bash
claude --plugin-dir .                       # try it in one session
claude plugin validate . --strict
python3 skills/conventions/scripts/test_prove.py
claude plugin eval .                        # evals/<case>/
python3 tools/trigger_eval.py skills/add-unit
```
