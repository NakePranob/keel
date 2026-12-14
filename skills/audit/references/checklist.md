# What the reading may have missed

Audit step 4. Open it after you have read the code and written down your own
findings: it is a net behind you, not the route. What this project has that is
not here matters more than what is.

## The record against time

Nothing else forces these.

- Exceptions (the linter's suppression comments and ignore lists) that end
  within 30 days or already have, and those with no reason or date.
- `not yet` rows broken since, or whose `look again` month has come; `Later`
  topics in `QUESTIONS.md` that now apply, and questions still unanswered.
- What no check holds: the count of `review` and `not yet` rows.
- An `AGENTS.md` over about 150 lines, with what to take out: an explanation
  that belongs in a topic file, a row a check already holds, what the code
  shows anyway, text repeated from an ADR.
- The same fact in more than one place: a rule in `AGENTS.md` and again in an
  ADR, a doc or a config comment. Copies that disagree are a finding now; copies
  that agree are one the day either changes. `../../govern/references/record.md`
  ("One home for each fact") says which one stays.
- ADRs that are not true as they stand: a banner saying another one changed
  part of it, a replaced one still in the folder, one that now fails the three
  questions in `../../govern/references/adr.md`. List them in one `decision`
  issue, each with what would be merged, moved or deleted, for the owner to
  pick; delete nothing yourself.
- A spec whose tickets are all closed and is not marked `built`.
- What `AGENTS.md`, the README and the docs say that the code no longer does.

## The same thing done two ways

More than one way across units is a finding even when each looks fine alone.
Usual places: errors, validation, data access, auth checks, shared components,
dates, money, state, and the topics of the stack's pack
(`../../govern/references/packs/`).

## A user interface

No linter counts these:

- a primitive the project already has, bypassed: an installed icon library
  next to inline `<svg>`, a shared `Button` next to hand-styled ones (count
  both sides);
- the same class string (classes sorted) in two or more files
  (`scan.py … classes`), and style constants of one name that differ between
  files;
- overlays built by hand and whether they set `role="dialog"`, `aria-modal`
  and close on Escape;
- the same hook-shaped sequence in many components (load the session, redirect
  when signed out): a missing shared hook, or a server guard;
- the same value logic (clamping a score, formatting a date) done differently.
