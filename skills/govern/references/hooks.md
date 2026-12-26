# Hooks and blocked actions (Claude Code)

CI catches a violation after the agent has finished; the agent learns faster
when the check runs while it works. Read this only when setting up or updating
hooks or blocked actions in `.claude/settings.json` (each needs the owner's
yes; other agents still rely on CI).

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

## Actions nothing can take back

A check reads what was written. An action that destroys something is over before
any check runs, and a sentence in `AGENTS.md` only asks. For each thing an agent
can do in this project, ask: done once by mistake, can it be taken back?

- **Yes** → a line with its reason is enough, or nothing.
- **No** → offer the owner a block in the agent app's own permission settings,
  which refuses before the action runs. Say what the block costs: it holds when
  the owner asks for the action too, so the owner runs it by hand.

Write a block on the owner's yes, and hold it to the two examples of any rule:
on a throwaway copy, see it refuse the action in each way it is commonly
written, and see the everyday work beside it still pass. Look first at what the
project's own scripts, skills and past sessions really run: a block that stops
harmless daily work gets switched off, and then it stops nothing.
