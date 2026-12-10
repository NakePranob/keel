# Trigger matrix — 2026-12-08

Command:

```bash
python3 tools/trigger_matrix.py \
  --fixture /Users/onphaeng/OpenBot/Projects/keel-pilot \
  --runs 1 --max-turns 4 --timeout 150 --workers 4
```

Method: each skill's description was injected as a command in a scratch copy
of `keel-pilot`; one run per query; a run counts as a trigger when it calls
that skill. Claude Code 2.1.212. This is the trigger half of the matrix, not
`claude plugin eval` behavioural cases.

| Skill | Passed | Total | Rate | False triggers | Misses |
|---|---:|---:|---:|---:|---:|
| add-unit | 16 | 17 | 94% | 0 | 1 |
| audit | 10 | 10 | 100% | 0 | 0 |
| brief | 14 | 14 | 100% | 0 | 0 |
| change-unit | 16 | 16 | 100% | 0 | 0 |
| conventions | 13 | 14 | 93% | 0 | 1 |
| correct | 14 | 14 | 100% | 0 | 0 |
| prove | 13 | 13 | 100% | 0 | 0 |
| refactor | 12 | 13 | 92% | 0 | 1 |
| review | 12 | 14 | 86% | 0 | 2 |
| spec | 12 | 14 | 86% | 0 | 2 |
| verify | 13 | 14 | 93% | 0 | 1 |

No false triggers: every "should not fire" query stayed away. The misses
are "should fire but did not"; none is in the add-vs-edit, audit-vs-review or
prove-vs-verify pairs that a rename would target.

## Decision

Do not rename in 1.0. `change-unit` routes every case correctly, `add-unit`
misses one, and the current names already separate the work; a rename is cost
without a measured gain. Revisit after the behavioural `claude plugin eval`
cases exist and after `spec` is run on a real owner question (its two misses
are the generic "plan this feature" phrasings, not the decision boundary).

## Post-trim re-run — 2026-12-08

After moving `conventions` step 5 and "Deciding one point" into
`references/`, and shortening three descriptions (`conventions`,
`change-unit`, `refactor`), the same command was re-run for those three
skills on the same fixture, one run per query:

| Skill | Before | After | False triggers |
|---|---:|---:|---:|
| conventions | 13/14 | 14/14 | 0 |
| change-unit | 16/16 | 16/16 | 0 |
| refactor | 12/13 | 12/13 | 0 |

One run per query, so read `conventions` 14/14 as parity with 13/14, not an
improvement. The other ten descriptions are unchanged.

## `review` re-measure — 2026-12-09

After the description gained "uncommitted changes, a diff before commit"
and the skill gained the blast-radius gate, the same command was run for
`review` on the same fixture, one run per query:

| Skill | Baseline | After | False triggers |
|---|---:|---:|---:|
| review | 12/14 | 14/14 | 0 |

The case that was 0/3 ("check the working tree for problems before commit")
now fires. One run per query, so this is a working signal, not a stable rate.
