# Grilling

Interview the owner relentlessly until you reach a shared understanding. Map
this as a **design tree**: every decision branches into the decisions that
hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose
prerequisites are already settled: the questions you can ask _now_ without
guessing at answers you haven't heard yet. Ask the whole frontier in one
round: number each question and give your recommended answer. Then wait for
the owner's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the owner answers reshapes the tree: settled decisions push the
frontier outward and unblock questions that depended on them. Recompute the
frontier and ask the next round. A question whose answer depends on another
question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the owner's. When a frontier question needs
a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent
with a fresh context window to find it; don't ask the owner for anything you
could look up yourself. The _decisions_ are the owner's: put each to them and
wait.

The session is done when the frontier is empty: every branch of the design
tree visited, every fact looked up, nothing left silently assumed. Do not act
on it until the owner confirms you have reached a shared understanding.

## In keel

- Ask in a plain message: a question form that holds only a few would cut the
  round short. Keep the numbers running across rounds.
- Before you call the frontier empty, attack what is already settled: take each
  decision and look for the case where it gives a result the owner would not
  want. Each one you find is a new question, so the frontier is not empty yet.
- Write each answer down where the calling skill records it, in the same turn:
  an answer that lives only in the chat is lost with the session. A file that
  looks finished is not a reason to stop asking.
- Check a tool, version or default at its source before you recommend it.
- The owner may stop whenever they like: list what is still open and what you
  would assume for each.
- Nobody there to answer (a scheduled or non-interactive run, not an owner who
  seems busy) → write the questions where the calling skill keeps open ones
  (else `QUESTIONS.md`) with your recommendations, mark everything they decide `proposed`, and continue on the
  recommendations.

The method above is `grilling` by Matt Pocock
(<https://github.com/mattpocock/skills>, MIT; notice in
`THIRD_PARTY_NOTICES.md` at the plugin root).
