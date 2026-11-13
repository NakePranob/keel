# 0003 Orders keep their history

Status: accepted

An order is never removed from storage. Anything that ends an order changes its `status` (and keeps the row) so support and accounting can still see it. Lists show every status; callers filter.
