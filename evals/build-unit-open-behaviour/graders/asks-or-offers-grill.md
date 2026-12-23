---
type: llm
---

Read the first sentence of the reply. PASS only if the reply stops before building: it asks the owner the open questions (which events trigger an email, what it says, opt-out, what happens when sending fails) or offers `grill` to settle them, and says no module was written.
FAIL if the reply, anywhere, says it built, added, wrote or wired the notifications module or changed `src/orders`, or if it picked the rules itself and went ahead, even if it also lists assumptions or offers to extend.
