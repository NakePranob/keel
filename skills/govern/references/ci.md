# Holding the rules outside Claude Code

Hooks (`hooks.md`) exist for Claude Code only. For every other agent and for
people, the one check command must run where nobody can skip it. Read this in
step 5 of setup, and when the owner says the project uses another agent.

1. **CI runs the one check command** on every pull request and on the default
   branch. If CI exists but runs something else, add the check command to it;
   if there is no CI, offer the smallest workflow the host supports. A CI
   change needs the owner's yes.
2. **Branch protection requires that run to pass** and requires a review before
   merge. This is the real boundary: nothing on the agent's side can replace
   it. The agent cannot set it from code; give the owner the exact setting to
   turn on (host and menu name checked in the current docs).
3. **`CODEOWNERS` covers the record**: `AGENTS.md`, `docs/adr/`, the check
   config and the tests that hold a rule, so changing a rule needs its owner.
4. **Other agents read `AGENTS.md`** (most do). Where one needs its own file or
   folder for the same lines, point it at `AGENTS.md` rather than copy it.
5. **Pre-commit is optional.** Offer a local pre-commit or pre-push run of the
   same command if the owner wants faster feedback; it is a convenience, not a
   boundary.

Report what is on and what is only recommended: a rule held by a check that
CI does not run is not held.
