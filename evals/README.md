# Behavioural evals

Each `audit-*`, `govern-*`, `build-unit-*`, `goal-*` or `grill-*` folder is a `claude plugin eval` case
(Claude Code v2.1.269+): a fixture repo built by `fixture.sh`, a prompt, and
graders. Deterministic graders (`tool_used`, `regex`, `file_exists`) hold the
mechanical rules; `llm` graders judge the reply.

    claude plugin eval . --scaffold --allow-tools Bash --runs 1 --case 'audit-*'
    claude plugin eval . --scaffold --allow-tools Write Edit Bash --runs 1 --case 'govern-*'

`--scaffold` runs the fixture scripts in this folder; `--allow-tools Bash`
lets the agent run git and grep, and `Write`/`Edit` let the govern cases
record decisions (in the eval sandbox, without network). The govern
setup case is long: keep `--runs 1` while iterating.
Results go to `evals/results/` (gitignored). Trigger evals stay in
`skills/*/evals/trigger.json` and run against a real project:

    python3 tools/trigger_eval.py skills/build-unit --fixture <project dir>

To run every skill's trigger cases and compare them in one table:

    python3 tools/trigger_matrix.py --fixture <project dir> --runs 1

The matrix prints pass rate, false triggers and misses per skill; that table,
not an opinion, is what a rename decision uses.

Without Claude Code 2.1.269+ (`claude plugin eval` missing), run a case several
times with plain `claude -p` and get a pass count per grader. `tool_used`
graders are checked by regex, `llm` graders by a second tool-less call:

    python3 tools/case_eval.py build-unit-no-structure --runs 4

Not run in CI (it spends tokens and results vary run to run); read the counts,
not a single pass.
