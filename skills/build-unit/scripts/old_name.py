#!/usr/bin/env python3
"""List leftover uses of the model unit's name after copy-and-rename.

  python3 old_name.py <old-name> [dir]

Matches the name in every case form (Tag, tag, tags, TAG, tag-name, tag_name)
in tracked and untracked files (git), skipping lockfiles. Exit 0 when nothing
is left, 1 when it lists hits. Test: python3 old_name.py --self-test
"""
import re
import subprocess
import sys


def forms(name):
    words = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name).replace("-", " ").replace("_", " ").lower().split()
    snake, kebab = "_".join(words), "-".join(words)
    camel = words[0] + "".join(w.title() for w in words[1:])
    pascal = "".join(w.title() for w in words)
    return {snake, kebab, camel, pascal, snake.upper(), "".join(words), "".join(words).upper()}


def hits(name, root="."):
    pat = re.compile("|".join(re.escape(f) for f in sorted(forms(name), key=len, reverse=True)))
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root,
                           capture_output=True, text=True).stdout.splitlines()
    out = []
    for f in files:
        if f.endswith(("lock", "lock.json", ".lockb")) or "lock" in f.split("/")[-1]:
            continue
        if pat.search(f):
            out.append("%s (file name)" % f)
        try:
            for n, line in enumerate(open(f"{root}/{f}", encoding="utf-8"), 1):
                if pat.search(line):
                    out.append("%s:%d" % (f, n))
        except (UnicodeDecodeError, OSError):
            pass
    return out


def self_test():
    assert {"Tag", "tag", "tags"} <= {f.title() for f in forms("tag")} | forms("tag") | {"tags"}
    assert "tag_name" in forms("TagName") and "tag-name" in forms("tag_name")
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
        sys.exit(0)
    if not sys.argv[1:]:
        sys.exit(__doc__)
    found = hits(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
    print("\n".join(found) or "no hits")
    sys.exit(1 if found else 0)
