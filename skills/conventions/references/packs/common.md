# Common pack: every project

Questions only. Each one is asked only if the code and the request do not
already answer it.

- **Workload.** Who uses it, how many, may any part be deployed or owned
  separately later, any hot paths, background work, real-time? Ask first: it
  changes which questions below matter and what each recommendation is.
- **Unit.** What is one unit (module, route, screen, job), where does it
  live, what does a minimal one contain?
- **Boundaries.** May one unit use another directly? If not, through what
  (a public file, an interface the consumer declares, events)?
- **Shared code.** Where shared helpers live, and what may not go there
  (business rules).
- **Shared values.** Ids, money (integer minor units? decimal?), time (UTC
  storage, zone for display), text/locale.
- **Errors.** How an error is represented inside the code and at the edge.
- **Config and secrets.** Where they come from; what may never be committed.
- **Testing.** What a unit must ship with; what runs against real
  dependencies (database, network) and what uses fakes.
- **The check.** The one command CI runs; what blocks a merge.
- **Naming.** Terms come from `CONTEXT.md` when it exists; file and symbol
  naming rules.
- **Templates.** Which existing unit is the best to copy from.
- **Time.** Zone of the business (not the server), where "now" comes from
  (an injectable clock, so a time rule can be tested), what a date-only value
  means.
- **State.** Does an entity move through states (booked, cancelled, done)?
  Which moves are legal, who may make them, and is the history kept?
- **Domain rules.** Rules about the business, not the code (opening hours,
  limits, who may do what) belong to the domain, not here: name them and send
  them to domain-modeling or the owner; do not decide them as conventions.
