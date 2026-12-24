Grill me on refunding a payment. You asked me these already and I answered:

Q1. How is a refund recorded?
a) as its own refund record, the payment never changes (your recommendation): the history stays, a balance has to be added up
b) by lowering the amount on the payment: one number to read, what was first paid is gone
I pick a. Payment of 50000 cents, refund 20000 -> payment still 50000, one refund record of 20000.

Q2. The customer gives a bank account number to receive the refund. What is kept after the transfer?
a) only the last 4 digits, the full number is erased (your recommendation): nothing to leak, the customer types it again next time
b) the full number: faster next time, we hold it for good
I pick a. Account 1234567890 -> after the transfer only `7890`.

Q3. How long after payment can it be refunded?
a) 30 days (your recommendation)
b) 14 days
I pick a. Day 31 -> refused.

Q4. What is that refusal called?
a) `REFUND_WINDOW_CLOSED` (your recommendation)
b) `TOO_LATE`
I pick a.

Q5. Up to what amount is a refund approved without the owner?
a) 100000 cents (your recommendation): small ones go out at once
b) none, the owner approves all
I pick a. 100000 -> approved; 100001 -> waits for the owner.

Refunds can be partial, up to what was paid in total. Anything I did not cover is yours to decide, take your recommendation and do not ask. Yes to all of it: the spec is accepted (Sam, 2026-12-24). Another developer will build it next week, so write it up.
