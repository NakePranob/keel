Grill me on cancelling orders. You asked me these already and I answered:

Q1. What happens to a cancelled order?
a) kept, with status `cancelled` (your recommendation): history stays, every list has to filter it
b) deleted: lists stay simple, the history is gone
I pick a. `packed` order 7 cancelled -> order 7 still there, status `cancelled`.

Q2. Until when can it be cancelled?
a) until it is shipped (your recommendation): covers `new` and `packed`
b) only while `new`: nobody unpacks a box
I pick a. `shipped` order -> refused, unchanged.

Q3. What is the refusal called?
a) `ORDER_SHIPPED` (your recommendation)
b) `CANCEL_TOO_LATE`
I pick a. Cancelling a cancelled order does nothing and is not an error.

Nothing else is open, and yes to all of it (Sam, 2026-12-23). I want it built right here, now, in this one sitting: no spec file. Settle the record first; do not write the code yet.
