---
name: tidy
description: >-
  Find which of a project's working copies (git worktrees), local branches and
  open change requests can go, because the work landed, was turned down or was
  abandoned, and remove what the owner confirms without losing unsaved work.
  Use to clean up or prune worktrees, branches or stale pull requests, when
  worktrees fill the disk, or after a run of parallel work. Cleaning caches or
  the rest of the machine is not this; dead code is refactor.
---

# Tidy

A finished piece leaves its working copy behind, with everything it installed
and built. Nobody deletes it, because nobody remembers whether something in it
was never saved. This skill answers that for each one, and removes only what
would lose nothing.

## 1. Look

Find out which branch work lands on (`AGENTS.md` says; else the one finished
work goes into). Bring the remote's state up to date, then run from the
repository:

```bash
git fetch --prune
python3 <this skill>/scripts/tidy.py --into origin/<that branch>
```

It changes nothing. Leave `--into` out and it uses the usual main branches. It
puts every working copy and local branch in one of three groups:

- **can go**: the work has landed, nothing in it is unsaved, and nothing is
  running from it;
- **ask the owner**: landed with files never committed, or not landed and
  untouched for two weeks (`--idle <days>` changes that);
- **keep**: still being worked on, locked, in use, or the main one.

"Running from it" sees only programs started inside the copy. One that sits in a
temporary folder, or that this owner did not make, may belong to another agent
at work: treat it as *ask the owner*, whatever the list says.

Work that was changed while it landed does not look landed to git. When the
project's host can list merged changes, write each one's branch and last commit
to a file outside the repository, one `<branch> <sha>` a line, and pass it as
`--landed <file>`.

Then list the changes still open on the host, when there is one you can reach,
with when each last moved. One whose work has landed another way, or that
nobody has touched for as long as an abandoned branch, goes with *ask the
owner*. A bot's update is not abandoned work: say what it updates and whether
its check passes.

## 2. Find out about the ones to ask

For each, look at what would be lost and say it in a line: what the unsaved
files are, what the commits that never landed do, whether the same thing is in
the main line now under another name. "Untouched 40 days" is not an answer;
"half of a filter the main line has had since" is. Recommend one of: remove,
save first, or keep.

## 3. Show, and ask once

The three groups, with sizes and the reason for each. Name the ignored files the
list says the main copy has no equal of, above all local settings and secrets:
they go with the working copy and nothing brings them back. Say that a measured size is the most it can
free: copies may share files on disk.

Asked only what can go → stop here. Nothing is removed, and no change on the
host is closed, before the owner's yes to a list they have seen. The yes to
*can go* does not cover *ask the owner*: each of those needs its own word.

## 4. Remove

```bash
python3 <this skill>/scripts/tidy.py --into origin/<that branch> --remove <name> ...
```

with the same `--landed` as before. It judges each name again and refuses one
that is no longer in *can go*. Never force past a refusal.

One the owner gave up from *ask the owner* is removed by hand, after its unsaved
files are committed to its branch or put where the owner says, unless they said
to lose them. Its branch stays unless they gave that up too.

Close a change on the host with a line saying why. A branch on the host is
deleted only when the owner asks for that.

## Report

What was removed, each with the commit it was at, which brings a branch back
(`git branch <name> <sha>`); the disk space before and after, measured; what was
kept and why; and what still waits for the owner.
