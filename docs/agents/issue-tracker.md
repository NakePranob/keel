# Issue tracker: local markdown in `docs/issues/`

Issues and specs for this repo live as markdown files in `docs/issues/`.
The GitHub repo is public; nothing here goes to GitHub Issues unless the
owner asks.

## Conventions

- One file per issue or spec: `docs/issues/<YYYY-MM-DD>-<slug>.md`, flat,
  no subfolders. The folder is created with the first file.
- Near the top, a `Labels:` line (`build`, `spec`, `ready-for-agent`, ...)
  and a `Status:` line (`open`, `in-progress`, `done`).
- A spec's tickets are separate files named after it
  (`<date>-<spec-slug>-01-<ticket>.md`), each with a `Spec:` line pointing at
  the spec file and a `Blocked by:` line listing the files it waits for.
- The result goes under a `## Result` heading when done; discussion appends
  under `## Comments`.

## When a skill says "publish to the issue tracker"

Create a new file in `docs/issues/` following the conventions above.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path
or the slug.
