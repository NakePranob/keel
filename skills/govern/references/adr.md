# ADRs: `docs/adr/`

An ADR says why. The code says what the app does, and a check or a row says
what nobody may do; an ADR points at those and never repeats them.

## Does it need one?

Picture someone changing this in a year without knowing why it is so. Write an
ADR only when all three hold:

- **it costs**: putting it back would be expensive;
- **they would wonder**: nothing in the code tells them why;
- **there was a choice**: a real alternative was weighed and turned down.

One of them missing → no ADR: the reason fits in the row's Why, a comment
beside the check, or nowhere. Ask it of each decision, not of a topic. A topic
("errors", "testing") is several decisions, and most of them fail. A
check that holds the rule does not settle it either way: the check says what,
and the question here is whether the why would be missed.

## Write it

```markdown
# <The decision, as a sentence>

Status: proposed | accepted, <who>, <YYYY-MM-DD>

<One to three sentences: what forced a choice, what was decided, why this over
the alternative.>
```

One decision per file. The file name is the date plus the decision
(`<YYYY-MM-DD>-cancel-keeps-the-order.md`, not `0004-orders.md`), so
`ls docs/adr` is the index and parallel branches never collide on sequence
numbers. Add a line only when the next
reader would be misled without it: an alternative someone will propose again, a
consequence nobody would guess, the source it rests on
(`<skill or URL>, checked <date>`), the check that holds it
(`Held by: <file>`). Field lists, steps and limits belong to the code, the
spec or a topic file.

`accepted` is written only from the owner's own answer.

## When the decision changes

What is in `docs/adr/` is true today, whole, in one file per decision. So a
change, even of one part, is a new ADR that reads complete on its own: what
still holds, what is new, and in a sentence what was done before and why it was
dropped, in words and not by the old number, which is about to be gone. Once the owner accepts it, in the same commit:

1. delete the old file; git keeps it;
2. search for its number and file name, and point every mention at the new one;
3. change the check or row that held it.

Never a banner on the old one ("partly changed by 0012"): whoever reads its
title or its middle follows what is no longer true. While the new one is
`proposed`, the old one stands. An ADR that no longer passes the three
questions is deleted the same way, on the owner's yes, after whatever it alone
said has moved to where it belongs.

ADRs written before keel stay as they are, whatever their format, until their
decision changes.
