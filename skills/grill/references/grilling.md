# Grilling

Interview the owner relentlessly until you reach a shared understanding. Map
this as a **design tree**: every decision branches into the decisions that
hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose
prerequisites are already settled: the questions you can ask _now_ without
guessing at answers you haven't heard yet. Ask the frontier one subject at a
time: a round is one to three questions about one subject, starting with the
subject most other decisions wait on. Then wait for the owner's answers before
the next round.

Each round the owner answers reshapes the tree: settled decisions push the
frontier outward and unblock questions that depended on them. Recompute the
frontier and ask the next round, until no subject is left. A question whose
answer depends on another question still open in this round belongs to a
_later_ round, not this one.

## Asking a round

The owner should be able to answer by picking, without scrolling back or
opening anything. So each question carries:

- what it decides, in the owner's words, and the fact that makes it a question
  now (what the code does, what the request says);
- two or three options that really differ, your recommended one first and
  marked so, each with the one gain or cost that would decide it, in one short
  line.

The owner can always answer in their own words instead. A question with no
honest options is asked open, with your recommended answer, and not dressed up
as a choice.

**You have a tool that shows the user a question with options to pick** → ask
the round with it, within the limits it states. Put everything the owner needs
inside the question and its options: text written before the form may never be
shown. An open question goes in a message, in a round of its own.

**You have none, or it is refused** → ask in a message, in this shape, in the
owner's language, and end the turn there:

```
**<subject>** (subject <n> of <subjects open now>)

**Q1. <question>** <the fact that makes it a question now>
- **a) <option> (recommended)**: <what it gives or costs>
- **b) <option>**: <what it gives or costs>

**Q2. <question>** <the fact that makes it a question now>
- **a) <option> (recommended)**: <what it gives or costs>
- **b) <option>**: <what it gives or costs>

Reply `ok` to take every recommendation, or like `1b 2a`.
```

Keep the question numbers running across rounds. A question that comes back
without the owner's answer (skipped, dismissed, timed out, filled in by the
tool) is still open: ask it again in a message, and never take your own
recommendation as their answer.

## Facts, decisions, and the end

Finding _facts_ is your job, never the owner's. When a frontier question needs
a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent
with a fresh context window to find it; don't ask the owner for anything you
could look up yourself. The _decisions_ are the owner's: put each to them and
wait.

The session is done when the frontier is empty: every branch of the design
tree visited, every fact looked up, nothing left silently assumed. Do not act
on it until the owner confirms you have reached a shared understanding.

## In keel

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

The method is adapted from `grilling` by Matt Pocock
(<https://github.com/mattpocock/skills>, MIT; notice in
`THIRD_PARTY_NOTICES.md` at the plugin root). How a round is asked is keel's
own.
