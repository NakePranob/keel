# How to ask

A conventions session is an interview, not a form. This file is the method
`conventions` step 3 uses: what to ask, in what order, and when to stop.
Small mode asks only the questions on its short list; everything here still
applies to how each of those is asked.

## The design tree

Every question can be split into questions that depend on it. "Does the unit
have layers?" depends on "what is a unit?"; "where does money round?" depends
on "is there money?". Draw that tree before asking, from the packs that
apply, the code, and the ADRs. A question whose parent is undecided is not
ready; asking it now forces the owner to guess the parent.

**The frontier** is the set of questions whose parents are all decided and
which are still open. Ask the frontier, not a numbered script. When answers
open new questions (they usually do), the frontier for the next round is the
new set; when an answer closes a branch, drop every question under it.

## The round

1. List the frontier for this round, at most five questions.
2. For each: what the code does today (file and behaviour), at least two
   options with what each costs later, and your recommendation first with its
   reason. Number them `Q1`…`Qn` across the session, never restarting.
3. Ask the whole frontier in one message. Do not ask one question, wait, then
   ask the next unless the next genuinely reads the previous answer.
4. As each answer arrives, write it to `.conventions/interview.md` and, when
   it decides something, to the ADR and `rules.json` with its rule id in the
   same turn. An answer that lives only in the chat is lost when the session
   ends.
5. Recompute the frontier. If it is empty, go to step 4 of the skill.

```text
Q4. How do features talk to each other?
    Today: cart imports catalog/products.ts directly.
    a) Only through each feature's index.ts. Costs: one export per use.
    b) Anything goes. Costs: every feature can break every other.
    Recommended: a), and the existing cart import becomes the first fix.
```

## Find facts yourself

Before writing a question, answer it from what is already here: read the
file, run the command, read the manifest, the CI config, the README, the
ADRs, `GLOSSARY.md`. Ask the owner only what the project cannot answer.
Never ask a fact question ("which test runner?") when `package.json` says it.

When a tool, version or default is part of the recommendation, check the real
thing (`--version`, `--help`, official docs) and name the source. A
recommendation about structure or a pattern names the source from
`sources.md` it rests on, or says it rests on none. An unverified
recommendation is a guess with a citation painted on.

## Stop at the rule

Keep asking while an answer would change a rule, a template or the shape of
the next unit. Stop when it would not: the default, the library choice inside
one unit, and the style nobody will copy are not convention questions. Do not
interview until the frontier is empty for its own sake; the goal is a record
the next unit can follow, not a complete design document.

When the owner is unreachable, write the frontier to `QUESTIONS.md` with the
same options and recommendation, mark the ADR `Status: proposed` and each
rule `"proposed": "QUESTIONS.md Q<n>"`, and continue on the recommendation.
Only the owner accepts a decision.

## Small mode

Small asks only the frontier the first unit cannot be built without: what a
unit is, where it lives, who may use whom, `known-places`, `unit-shape`, the
"First unit runs" item, the check command, and one template. Do not expand
the tree into errors, money, time, auth and the rest; those questions open
when a unit first needs them ("Point (one open decision)"). An answer the README or
an ADR already gives is recorded, never asked again.
