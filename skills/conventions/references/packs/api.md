# API pack: HTTP/JSON, gRPC or similar

- **Response shape.** Single item, list, empty; envelope or bare.
- **Error body.** Shape (RFC 9457 problem+json or own), code format, where
  codes are declared, validation details.
- **Status codes.** 400 vs 422 for validation; 409 for conflicts; 404 vs 403
  for things the caller may not see.
- **Paging.** Offset or cursor, default and maximum size, total or not, how
  a bad value is answered.
- **Auth and permissions.** Who the caller is, how a permission is named and
  checked, which routes are public (one visible list).
- **Audit.** Which changes are recorded, by whom, where.
- **Data ownership.** Which unit owns which table; may a unit read another's
  tables; foreign keys across units.
- **Migrations.** Tool, file naming, up/down pairs, generated or hand-written,
  who applies them.
- **Tenancy.** One tenant or many; column and filter, or schema, or row-level
  security.
- **Deleting and concurrent edits.** Soft or hard delete; optimistic locking.
- **Idempotency and retries.** Which writes may be retried; keys.
- **Versioning.** URL, header, or never-break; what counts as breaking.
- **Invariants the database must hold.** What may never be true across rows
  (two bookings for one resource at one time, a negative balance): enforce it
  with a constraint or a transaction, not only a read-then-write in code, or
  a second process breaks it.
