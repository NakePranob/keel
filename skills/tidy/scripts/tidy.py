#!/usr/bin/env python3
"""Which working copies and local branches of this repo can go?

  python3 tidy.py                     list them in three groups; changes nothing
  python3 tidy.py --remove NAME ...   remove the named ones that are still in "can go"

  --into REF     a branch work lands on (repeatable; default: the remote's default
                 branch and whichever of main, master, trunk, develop it has)
  --landed FILE  lines of "<branch> <sha>": heads the host says were merged
  --idle DAYS    untouched this long counts as abandoned (default 14)
  --no-size      skip measuring, which is slow on big copies

Work has landed when its tip is in a branch it lands on, when one commit there
makes the same change (a squash), or when the tip is at or behind a head in
--landed. Run `git fetch --prune` first: this reads only what is on this machine.
"""
import argparse
import filecmp
import os
import shutil
import subprocess
import sys
import time

DAY = 86400
MAIN_LINES = ("main", "master", "trunk", "develop")


def git(*args, cwd=None, data=None):
    r = subprocess.run(["git", *args], cwd=cwd, input=data, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace").strip()


def out(*args, cwd=None):
    return git(*args, cwd=cwd)[1].strip()


def ok(*args):
    return git(*args)[0] == 0


def patch_ids(text):
    """{patch id: commit} for a `git log -p` or a bare diff."""
    ids = {}
    for line in git("patch-id", "--stable", data=text)[1].splitlines():
        pid, commit = line.split()
        ids[pid] = commit
    return ids


def raw(*args):
    return subprocess.run(["git", *args], capture_output=True).stdout


class Landing:
    """Answers whether a commit's work is already in one of the targets."""

    def __init__(self, targets, landed):
        self.targets = targets
        self.landed = landed
        self.squashed = {}

    def how(self, branch, tip):
        for t in self.targets:
            if ok("merge-base", "--is-ancestor", tip, t):
                return "contained"
        for head in self.landed.get(branch, []):
            if tip == head or ok("merge-base", "--is-ancestor", tip, head):
                return "merged"
        for t in self.targets:
            base = out("merge-base", tip, t)
            if base and self.same_change(base, tip, t):
                return "squashed"
        return None

    def same_change(self, base, tip, target):
        diff = raw("diff", "--no-ext-diff", "--no-textconv", "--no-color", base, tip)
        if not diff.strip():
            return False
        if target not in self.squashed:
            self.squashed[target] = patch_ids(raw(
                "log", "-p", "--no-merges", "--first-parent", "--no-ext-diff", "--no-textconv",
                "--no-color", "-n", "3000", target))
        for pid in patch_ids(diff):
            commit = self.squashed[target].get(pid)
            if commit and self.same_binaries(base, tip, commit):
                return True
        return False

    @staticmethod
    def same_binaries(base, tip, commit):
        # a patch id says nothing about what is inside a binary file
        for line in out("diff", "--no-renames", "--numstat", base, tip).splitlines():
            added, _, path = line.split("\t", 2)
            if added == "-" and out("rev-parse", "-q", "--verify", f"{tip}:{path}") != \
                    out("rev-parse", "-q", "--verify", f"{commit}:{path}"):
                return False
        return True


def working_copies():
    items, cur = [], {}
    for line in out("worktree", "list", "--porcelain").splitlines() + [""]:
        key, _, value = line.partition(" ")
        if key == "worktree":
            cur = {"path": value, "branch": None, "locked": False}
        elif key == "HEAD":
            cur["tip"] = value
        elif key == "branch":
            cur["branch"] = value[len("refs/heads/"):]
        elif key == "locked":
            cur["locked"] = True
        elif not key and cur:
            items.append(cur)
            cur = {}
    return items


def in_use():
    """Folders some process is running from, or None when that cannot be told."""
    if not shutil.which("lsof"):
        return None
    r = subprocess.run(["lsof", "-w", "-d", "cwd", "-Fn"], capture_output=True)
    return {os.path.realpath(x[1:]) for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("n/")}


def touched(path, tip, changed):
    """When somebody last did something here: committed, switched, or edited a file."""
    times = [int(out("log", "-1", "--format=%ct", tip) or 0)]
    if path:
        log = os.path.join(out("rev-parse", "--absolute-git-dir", cwd=path), "logs", "HEAD")
        if os.path.exists(log):
            # the time inside the last entry: git's own upkeep rewrites the file
            with open(log, encoding="utf-8", errors="replace") as f:
                last = (f.read().splitlines() or [""])[-1].split("\t")[0].split()
            if len(last) > 2 and last[-2].isdigit():
                times.append(int(last[-2]))
        for f in (os.path.join(path, c) for c in changed):
            if os.path.exists(f):
                times.append(os.path.getmtime(f))
    return max(times)


def size_kb(path):
    r = subprocess.run(["du", "-sk", path], capture_output=True)
    head = r.stdout.split()
    return int(head[0]) if head else 0


def judge(item, landing, main, here, used, idle, names):
    """Put one working copy or branch in a group: go, ask or keep."""
    path, branch, tip = item.get("path"), item["branch"], item["tip"]
    changed = []
    if path:
        if os.path.realpath(path) == main:
            return "keep", "the main working copy"
        if os.path.realpath(path) == here:
            return "keep", "this command runs from it"
        if not os.path.isdir(path):
            return "ask", "its folder is gone; `git worktree prune` clears the entry"
        code, status, _ = git("status", "--porcelain", "-z", cwd=path)
        if code != 0:
            return "ask", "git cannot read it"
        entries = iter(status.split("\0"))
        for e in entries:
            if len(e) > 3:
                changed.append(e[3:])
                if e[0] in "RC":
                    next(entries, None)  # a rename is followed by its old path
        item["changed"] = changed
    item["touched"] = touched(path, tip, changed)
    days = int((time.time() - item["touched"]) // DAY)
    if path:
        if item["locked"]:
            return "keep", "locked"
        root = os.path.realpath(path)
        if used and any(u == root or u.startswith(root + os.sep) for u in used):
            return "keep", "something is running from it"
    how = landing.how(branch, tip)
    if branch in names:
        return "keep", "a branch work lands on"
    if changed:
        what = {"contained": f"nothing committed of its own, untouched {days} days,",
                None: f"not landed, untouched {days} days,"}.get(how, "its work landed, but")
        group = "ask" if how in ("merged", "squashed") or days >= idle else "keep"
        return group, f"{what} {len(changed)} files are not committed"
    if how == "contained" and days < 2:
        return "keep", "nothing of its own yet, or landed just now"
    if how:
        return "go", {"contained": "everything in it is in the main line",
                      "merged": "the host says it was merged",
                      "squashed": "one commit in the main line makes the same change"}[how]
    if days >= idle:
        return "ask", f"not landed, untouched {days} days"
    return "keep", f"not landed, touched {days} days ago"


def scan(a):
    targets = a.into or [t for t in ["origin/HEAD"] + ["origin/" + n for n in MAIN_LINES]
                         if ok("rev-parse", "-q", "--verify", t + "^{commit}")]
    for t in targets:
        if not ok("rev-parse", "-q", "--verify", t + "^{commit}"):
            sys.exit(f"no such ref: {t}")
    if not targets:
        sys.exit("cannot tell which branch work lands on: name it with --into")
    landed = {}
    if a.landed:
        with open(a.landed, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) == 2:
                    landed.setdefault(parts[0], []).append(parts[1])
    copies = working_copies()
    main = os.path.realpath(copies[0]["path"])
    here = os.path.realpath(out("rev-parse", "--show-toplevel") or copies[0]["path"])
    held = {c["branch"] for c in copies}
    # never offered, whatever --into says: losing one of these is never tidying
    names = {t.split("/", 1)[-1] for t in targets} | set(MAIN_LINES)
    names.add(out("rev-parse", "--abbrev-ref", "origin/HEAD").split("/", 1)[-1])
    items = list(copies)
    for line in out("for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads").splitlines():
        branch, tip = line.rsplit(" ", 1)
        if branch not in held and branch not in names:
            items.append({"path": None, "branch": branch, "tip": tip, "locked": False})
    landing, used = Landing(targets, landed), in_use()
    for i in items:
        i["group"], i["why"] = judge(i, landing, main, here, used, a.idle, names)
    return items, targets, used


def ignored(path):
    entries = out("status", "--porcelain", "-z", "--ignored", cwd=path).split("\0")
    return [e[3:] for e in entries if e.startswith("!! ")]


def only_here(path, main):
    """Ignored files, not folders, that the main working copy has no equal of."""
    found = []
    for name in ignored(path):
        mine, theirs = os.path.join(path, name), os.path.join(main, name)
        if os.path.isfile(mine) and not (os.path.isfile(theirs) and filecmp.cmp(mine, theirs, shallow=False)):
            found.append(name)
    return found


def label(item):
    name = item["branch"] or "(no branch)"
    return f"{name}  {item['path']}" if item["path"] else name


def report(items, targets, used, sizes):
    print("lands on: " + ", ".join(targets))
    if used is None:
        print("NOTE: cannot tell which copies something is running from")
    for group, title in (("go", "CAN GO"), ("ask", "ASK THE OWNER"), ("keep", "KEEP")):
        mine = [i for i in items if i["group"] == group]
        copies = [i for i in mine if i["path"]]
        if sizes and group != "keep":
            for i in copies:
                i["kb"] = size_kb(i["path"]) if os.path.isdir(i["path"]) else 0
            copies.sort(key=lambda i: -i["kb"])
        total = sum(i.get("kb", 0) for i in copies)
        print(f"\n{title}: {len(copies)} working copies" + (f", {total / 1048576:.1f} GB" if total else "")
              + f"; {len(mine) - len(copies)} branches with no copy")
        for i in copies + [i for i in mine if not i["path"]]:
            size = f"{i['kb'] / 1048576:.1f} GB  " if i.get("kb") else ""
            print(f"  {size}{label(i)} — {i['why']}")
            lost = only_here(i["path"], items[0]["path"]) if group != "keep" and i["path"] \
                and os.path.isdir(i["path"]) else []
            if lost:
                print("        ignored files the main copy has no equal of: " + " ".join(lost))


def remove(items, names):
    failed = False
    for name in names:
        found = [i for i in items if name == i["branch"] or
                 (i["path"] and os.path.realpath(name) == os.path.realpath(i["path"]))]
        if not found:
            print(f"kept    {name} — no such branch or working copy")
            failed = True
            continue
        i = found[0]
        if i["group"] != "go":
            print(f"kept    {label(i)} — {i['why']}")
            failed = True
            continue
        gone = []
        if i["path"]:
            gone = ignored(i["path"])
            code, _, err = git("worktree", "remove", i["path"])
            if code != 0:
                print(f"kept    {label(i)} — {err}")
                failed = True
                continue
        if i["branch"]:
            # the tip that was judged, so a commit made since then is not lost
            code, _, err = git("update-ref", "-d", "refs/heads/" + i["branch"], i["tip"])
            if code != 0:
                print(f"kept    branch {i['branch']} — {err}")
                failed = True
                continue
            git("config", "--remove-section", "branch." + i["branch"])
        print(f"removed {label(i)} — was at {i['tip'][:12]}")
        if gone:
            print("        ignored files that went with it: " + " ".join(gone))
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--into", action="append")
    ap.add_argument("--landed")
    ap.add_argument("--idle", type=int, default=14)
    ap.add_argument("--no-size", action="store_true")
    ap.add_argument("--remove", nargs="+", metavar="NAME")
    a = ap.parse_args()
    if not ok("rev-parse", "--git-dir"):
        sys.exit("not a git repository")
    items, targets, used = scan(a)
    if a.remove:
        sys.exit(1 if remove(items, a.remove) else 0)
    report(items, targets, used, not a.no_size)


if __name__ == "__main__":
    main()
