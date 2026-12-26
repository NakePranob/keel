# Common pack: every project

Questions only, and a start, not the whole set: ask too what this project has
that no pack names. Each one is asked only if the code and the request do not
already answer it.

- **Workload.** Who uses it, how many, may any part be deployed or owned
  separately later, any hot paths, background work, real-time? Ask first: it
  changes which questions below matter and what each recommendation is.
- **Parts.** Which parts the system has (API, customer web, back office,
  mobile, worker); one repo or several.
- **Stack.** Language, framework and database of each part.
- **Split.** Units by business area or by technical layer. Business area is
  the default: a change to one feature touches one unit. A technical split
  (controllers, services, repositories) puts every feature in every unit, so
  each change crosses all of them and the boundary is horizontal; choose it
  only when the app really is that thin (a CRUD service with no domain), and
  say the cost out loud when the owner picks it.
- **Inside a unit.** Flat, layered, clean/hexagonal; one shape or a lean
  and a full one. The answer decides the rules, not just the folders: a
  layered or hexagonal unit gets one import rule per layer edge (the domain
  imports nothing outside itself; the application imports the domain; the
  adapter imports both; only wiring imports an adapter), as a
  `layer-<name>` rule. Flat gets none.
- **Unit.** From the answers above: what is one unit in each part, where it
  lives, what a minimal one contains.
- **Boundaries.** May one unit use another directly? If not, through what
  (a public file, an interface the consumer declares, events)? Each unit
  exposes one entry file; another unit imports that and never a file inside
  it. A rule (`public-surface`) where the language cannot hide internals.
- **Cycles.** No import path returns to where it started, inside a unit or
  between them. One rule (`no-cycles`), held by
  dependency-cruiser, madge, import-linter or the stack's equivalent.
- **Shared code.** Where shared helpers live, and what may not go there
  (business rules). When code a unit needs already exists in another unit:
  moved to shared at the second copy or the third; a business rule two units
  need stays in one unit and the other calls it through its boundary.
  Agents copy before they search, so a duplication check (jscpd or the
  ecosystem's equivalent, with a threshold) holds it. Shared code never
  imports a unit (`shared-no-unit-import`), or it becomes the one place
  every unit depends on and the boundary is gone.
- **Size and dead code.** Longest file and function a unit may have (a lint
  rule such as `max-lines`); unused files and exports fail the check (knip,
  `deadcode`, the compiler's unused warnings as errors). A screen or module
  that grows past the limit is split the way the model unit is, not exempted.
- **Shared values.** Ids, money (integer minor units? decimal?), time (UTC
  storage, zone for display), text/locale.
- **Errors.** How an error is represented inside the code and at the edge.
- **Contract between halves.** In a monorepo, which side is the source of
  the API schema (spec generates code, or code generates spec), and how the
  other side's types stay in step; regenerating must leave no diff.
- **Auth and permissions.** Who the user is, how a permission is named, where
  it is checked; what each part does with it (refuse, hide, disable).
- **Personal data.** Which fields are personal; where stored; masked in logs
  and screens; how long kept; how deleted on request.
- **Security baseline.** Rate limits, CORS, secret scanning, what input is
  never trusted.
- **Input validation.** Where input is checked (at the edge, in the domain,
  both); whether one schema is shared across halves.
- **Dependencies.** What the work ahead needs, and how versions are pinned and
  updated (`choosing-tools.md`); may an agent add one unasked. Agents name
  packages that do not exist, and attackers register those names: who checks
  that a new one is real, maintained and not days old, and reviews the lockfile.
- **Format.** One formatter, run by the check.
- **Generated code.** What is generated (clients, queries, protobuf, mocks),
  the command that regenerates it, and that it is never edited by hand.
- **Logging.** Structured or not; levels; what may never be logged
  (personal data, secrets, tokens); a request or correlation id.
- **Feature flags.** Whether they exist, where they are read, how a dead
  flag is removed.
- **Config and secrets.** Where they come from; what may never be committed.
- **Environments.** Which exist (local, staging, production) and what
  differs between them.
- **Local dev and seed data.** The one command that runs the project; whether
  a unit ships seed data or fixtures.
- **First unit runs.** What the first unit needs, decided now, not
  deferred to it: how a caller signs in, and how a developer signs in
  locally without the real provider; CORS when parts run on different
  origins; ports that do not clash; migrations and the first one; how
  database tests get a database; the one command that runs it locally, an
  `.env.example`, and a "Run locally" line in `AGENTS.md`; a build that
  passes on a fresh clone.
- **Testing.** What a unit must ship with; which levels (unit, integration,
  end-to-end) and who runs each; what runs against real dependencies
  (database, network) and what uses fakes.
- **The check.** The one command CI runs; how long it may take, and its quick
  part for while writing; what blocks a merge.
- **Actions nothing can take back.** What an agent working here can run or touch
  that, done once by mistake, destroys work or data for good; which of these
  its own permission settings refuse, and what the owner then runs by hand
  (`../hooks.md`). Due from the first session: no later unit brings it up.
- **Naming.** Terms come from `GLOSSARY.md` (or `CONTEXT.md`) when it exists;
  file and symbol naming rules.
- **Git.** Commit format (Conventional, emoji, language, ticket id); branch
  naming and base branches; PR title, description and template; merge method
  (squash, rebase, merge); versioning, tags and changelog; whether
  agent-written commits carry a trailer (`Co-Authored-By:`, `Assisted-by:`)
  and which human signs off and answers for them. Recorded in a Git section in
  `AGENTS.md`, held by a commit-msg hook or CI. PR size is checkable (lines
  changed against the base, lockfiles and generated code excluded) and a limit
  is a CI step; what no tool sees (one PR does one thing) is a `review` row.
- **The unit to copy.** Which existing unit is the best to copy from. It
  shows: every kind of thing a unit does here (each pack lists its own), so
  no unit invents its own way.
- **Time.** Zone of the business (not the server), where "now" comes from
  (an injectable clock, so a time rule can be tested), what a date-only value
  means.
- **State.** Does an entity move through states (booked, cancelled, done)?
  Which moves are legal, who may make them, and is the history kept?
- **Domain rules.** Rules about the business, not the code (opening hours,
  limits, who may do what) belong to the domain, not here: name them and send
  them to the `grill` skill; do not decide them as conventions.
