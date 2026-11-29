# Behavioural evals

Each `audit-*` folder is a `claude plugin eval` case (Claude Code v2.1.269+):
a fixture repo built by `fixture.sh`, a prompt, and graders. Deterministic
graders (`tool_used`) hold the safety rules; `llm` graders judge the reply.

    claude plugin eval . --scaffold --allow-tools Bash --runs 1

`--scaffold` runs the fixture scripts in this folder; `--allow-tools Bash`
lets the agent run git and grep (in the eval sandbox, without network).
Results go to `evals/results/` (gitignored). Trigger evals stay in
`skills/*/evals/trigger.json`.
