# Project Hooks (Claude Code)

CI catches a violation after the agent has finished; the agent learns faster
when the check runs while it works. Read this only when setting up or updating
hooks in `.claude/settings.json` (each hook needs the owner's yes; other
agents still rely on CI).

Write hooks from the current hooks docs:

- **after an edit** (`PostToolUse` on `Edit|Write` under the units' place):
  the check, or its quick part, when it runs in under ~30 s. It reports; it
  cannot undo the edit.
- **before the agent finishes** (`Stop`): the full check, only when source
  files were modified (skip on clean or docs-only turns so read-only/interview
  skills are not blocked). A failure blocks the stop and hands the output back.
  Let a second stop through when the hook input says a stop hook is already
  active, so a check the agent cannot fix does not loop.
- **before an edit to the record** (`PreToolUse` on `Edit|Write`): refuse
  edits to `AGENTS.md`, `CLAUDE.md`, `docs/adr/`, and the config and test
  files that hold a rule, naming `govern` as the way to change them (`grill`
  for a business-rule ADR). Note that `Edit|Write` guards are an
  accidental-edit speedbump (`Bash` can bypass them); `CODEOWNERS` + branch
  protection in CI is the real boundary. While `govern` itself is building the
  record, the owner turns the hook off or runs it in a session without it.

The same check command runs in all three and in CI, so the agent never sees a
rule CI does not hold.
