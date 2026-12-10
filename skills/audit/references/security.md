# Security findings

This file is the detail behind `audit` step 3 (the security bucket) and
step 4 (where a finding is sent). Read it only when the audit found one.

## Verify before drafting

A security finding (who can become admin, data any user can read, a secret in
the tree) is not drift. Before it is drafted, verify it in a fresh subagent
that starts from "this is false" and must find the layer that actually
enforces access: the database policy, the server route, the storage rule.

- A check in client code is not a control; a client-only gate opens a page,
  not data.
- A finding whose trace does not reach that layer is dropped or downgraded.
- The verifier also looks one step further at the same layer (a bucket's
  listing next to its reads).
- Each finding that stays says what it depends on (a setting in the live
  project, a hand-run script being applied) and what its evidence is:
  `repo@<sha>`, or `live` when someone checked the running system.

## Where it goes

Security findings never go into a public issue, a public comment or a
committed file with their details. Where they go comes from the preflight:

| Host state | Where the finding goes |
|---|---|
| Private repo | a `security` issue |
| Public, caller can administer | a draft security advisory |
| Public, private vulnerability reporting on | one private report (`gh api repos/<o>/<r>/security-advisories/reports`) |
| Public, `SECURITY.md` names a contact | that contact: draft the message, the owner sends it |
| Public, none of these | a message for the owner to send privately; at most a public issue that asks for a contact and names no file, flaw or step |

A security finding says keel does not fix it: it goes to the owner, or a
security review (`/security-review` in Claude Code).

In `docs/audit/<date>.md` it appears as one line (its number, its layer, where
it was sent), never its details: those stay in chat and in the private
channel, since the report is a file in the tree and gets committed.
