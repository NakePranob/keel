# Ready for production

The detail behind audit's readiness pass. Read it only when the request is
about launch, production or readiness. The pass reads the same pinned SHA as
the rest of the audit, changes nothing, and sorts every finding into audit's
buckets (step 5): this file decides what to look at, not where it goes.

## Ask once, at the start

Before any topic, ask the owner one message with every yes the pass needs:
run the missing tools on the list below from outside the project (a
standalone binary, `npx --yes`, `pipx run`, `go run <tool>@<version>`;
never adding them to the manifest or lockfile, since the audit changes no
files but its own), use the network (dependency
advisories), and start the app locally (web measurements). Each no turns
the topics that need it into "not checked", with the command that would
check them. Never ask again midway, and never install, start or fetch
without the yes.

## Status per topic

Every topic gets exactly one line in the report, never silence:

- **passed**: what was run or read, and the evidence (tool and version, or
  file and line at the SHA);
- **finding**: the place, and its issue or draft (security: one line only,
  see `security.md`);
- **not checked**: why (no tool, no yes, no network, the app cannot start
  here) and the command that would check it;
- **not applicable**: why, in a few words (no prices, no jobs, no UI). A
  topic the code does not touch is not investigated. A topic `govern`
  already decided (a row, an ADR) is read from the record, not
  re-litigated.

"Not checked" is never written as "passed". A tool that exits zero proves
only what it scans: name its scope.

## Tools first

For each topic use the project's own tool if it has one, else the
maintained tool for the stack. Read the tool's `--help` or docs before
running it and record the version: flags change between releases. A tool
the project lacks goes on the install list of the opening message; with no
yes, read the code where reading can decide the topic, else "not checked".
Never write a checker for the audit.

## Topics

First, before the list: what is the worst day this product could have in its
first month, and what in the code lets it happen? Write down the answers, follow
each one into the code, and report them as topic 0. The topics below are what
goes wrong in most systems; topic 0 is what would go wrong in this one.

**1. Secrets.** In the tree and in the whole history: a key committed and
later deleted is still in every clone. Tool: gitleaks (a git scan, which
reads history) or the host's secret scanning when the repo has it. Without
a tool, search history for key-shaped strings and known prefixes
(`git log -p` over the pinned SHA). A hit is a security finding: report
that it must be rotated, not only removed, and never write the value
anywhere, the report and issues included.

**2. Dependencies with known vulnerabilities.** From the lockfile, with the
ecosystem's own audit (`npm audit`, `pnpm audit`, `pip-audit`,
`govulncheck`, `cargo audit`, `bundle audit`) or `osv-scanner` for any of
them. Needs the network; without it, "not checked". A finding names the
package, the installed and the fixed version, and whether the vulnerable
code path is reachable when that can be told.

**3. Access at the enforcing layer.** Every route, server action, API
handler, RPC and storage rule: who may call it, and which layer refuses
everyone else. Trace it as `security.md` says (a fresh subagent that starts
from "this is false"); a check only in client code is not a control. List
every entry point and its check, so a missing one stands out.

**4. Destructive migrations.** A migration that drops or renames a table or
column, narrows a type, or adds `NOT NULL` with no default on a table that
has rows. For each: does it have a way back (a down migration, an expand
and contract plan, a backup step), and does the code still read the old
shape during the deploy. Tool: the migration linter for the database
(squawk for PostgreSQL) when present; otherwise read the migrations.

**5. Money and time.** Amounts in floating point (a `float` column, `number`
arithmetic on prices, `parseFloat` on money) instead of integer minor units
or a decimal type; rounding done in more than one place. Times stored or
compared without a zone (`timestamp` without time zone, naive `datetime`,
`new Date()` on the server compared with a local date string).

**6. Contention and repeats.** Something two parties can claim at once (stock,
a slot, a seat, a username) with no unique constraint, lock or conditional
update at the database. Webhooks, jobs, retries and payment calls with no
idempotency key or dedupe, so a retry acts twice. Read the handler and the
schema together: a check in code before an insert is a race, not a guard.

**7. Operations.** Report each as present or missing, with where:

- errors reach an error tracker (an SDK initialised for server and client),
  not only the console;
- a health endpoint the host can probe, that checks what the app needs
  (the database), not only that the process is up;
- structured logs with a request or correlation id, and no personal data or
  secrets in them;
- configuration from the environment, with an example file that lists every
  variable and no real values;
- a written way to roll back a release (the host's rollback, the previous
  image, a migration that can run backwards) and to run the app locally.

Missing is a finding for the owner to decide (a `decision` issue), not a
fix the audit makes: it installs no monitoring.

**8. Web, when the app can run.** On the owner's yes to start it: the
production build's bundle size per route (the framework's build output),
accessibility with axe on the main pages, and Core Web Vitals with
Lighthouse on the same pages. Report numbers with the page and the tool
version. When the app cannot start here, or there is no yes, all three are
"not checked" with the commands; never estimate a number from the code.

## Report

`docs/audit/<date>.md` gets a "Ready for production" section after the
security heading and before the drift findings: one line per topic, in the
order above and topic 0 first, with its status. The "top three to act on" puts
readiness findings first, security first among them. A topic that failed in
two places, or that was fixed once and came back, is also offered to `correct`
as a rule, so CI catches the next one instead of the next audit.
