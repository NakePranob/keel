# Behavioural evals

Each `audit-*` or `conventions-*` folder is a `claude plugin eval` case
(Claude Code v2.1.269+): a fixture repo built by `fixture.sh`, a prompt, and
graders. Deterministic graders (`tool_used`, `regex`, `file_exists`) hold the
mechanical rules; `llm` graders judge the reply.

    claude plugin eval . --scaffold --allow-tools Bash --runs 1 --case 'audit-*'
    claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1 --case 'conventions-*'

`--scaffold` runs the fixture scripts in this folder; `--allow-tools Bash`
lets the agent run git and grep, and `Write`/`Edit` let the conventions cases
record decisions (in the eval sandbox, without network). The conventions
setup case is long: keep `--runs 1` while iterating.
Results go to `evals/results/` (gitignored). Trigger evals stay in
`skills/*/evals/trigger.json` and run against a real project:

    python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>

To run every skill's trigger cases and compare them in one table:

    python3 tools/trigger_matrix.py --fixture <project dir> --runs 1

The matrix prints pass rate, false triggers and misses per skill; that table,
not an opinion, is what a rename decision uses.
