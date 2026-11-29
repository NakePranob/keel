#!/usr/bin/env python3
"""Probes for the audit when the project's own detectors cannot run.

  python3 scan.py --root . [--rev <sha>] unused     files and exports nothing references
  python3 scan.py --root . [--rev <sha>] classes    one class string in two or more files

Standard library only; reads tracked files (`git ls-files`), or with --rev
the tree at that commit, so every pass of an audit reads the same code.
Everything printed is a candidate, not a verdict: a name built at runtime,
a barrel (`export *`), a path alias or a framework file the probe does not
know can make a used file look unused. Exit 0 unless git fails.
"""
import collections
import os
import re
import subprocess
import sys

SRC = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte")
# Files a framework or tool loads by name: never "unused".
ENTRY = re.compile(
    r"(^|/)(page|layout|template|default|loading|error|global-error|not-found|route|"
    r"middleware|proxy|instrumentation|opengraph-image|icon|sitemap|robots|manifest|"
    r"index|main|app|server|_app|_document)\.[a-z]+$|\.config\.[a-z]+$|\.d\.ts$|"
    r"(^|/)(test|tests|__tests__|e2e|scripts)/|\.(test|spec|stories)\.[a-z]+$")
EXPORT = re.compile(r"^export\s+(?:default\s+)?(?:async\s+)?(?:function\*?|const|let|class|type|interface|enum)\s+([A-Za-z_$][\w$]*)", re.M)
CLASS = re.compile(r"""\bclass(?:Name)?\s*=\s*\{?\s*["'`]([^"'`{}$]+)["'`]""")
MIN_CLASSES = 4  # shorter strings ("hidden", "flex gap-2") repeat by nature


def git(root, *args, data=None):
    r = subprocess.run(["git", "-C", root, *args], input=data, capture_output=True)
    if r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.decode().strip()}")
    return r.stdout


def files(root, rev):
    """{path: text} for tracked source files, at rev or in the work tree."""
    if rev:
        names = git(root, "ls-tree", "-r", "-z", "--name-only", rev).decode().split("\0")
    else:
        names = git(root, "ls-files", "-z").decode().split("\0")
    names = [n for n in names if n.endswith(SRC) and "node_modules/" not in n]
    if not rev:
        return {n: open(os.path.join(root, n), encoding="utf-8", errors="replace").read()
                for n in names if os.path.isfile(os.path.join(root, n))}
    out = git(root, "cat-file", "--batch", data="".join(f"{rev}:{n}\n" for n in names).encode())
    texts, i = {}, 0
    for n in names:  # each blob: "<sha> blob <size>\n<bytes>\n"
        nl = out.index(b"\n", i)
        size = int(out[i:nl].split()[2])
        texts[n] = out[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        i = nl + 1 + size + 1
    return texts


def stem(path):
    base = os.path.splitext(path)[0]
    return os.path.dirname(base) if base.endswith("/index") else base


def unused(texts):
    # ponytail: matches import specifiers by their last path segments, not by
    # resolving them; a real resolver (knip) is the upgrade when it can run.
    specs = collections.defaultdict(set)  # last segment -> files that import it
    for f, t in texts.items():
        for s in re.findall(r"""(?:from|import|require\(|import\()\s*["']([^"']+)["']""", t):
            last = s.rstrip("/").split("/")[-1]
            specs[os.path.splitext(last)[0] if last.endswith(SRC) else last].add(f)
    for f in sorted(texts):
        if ENTRY.search(f):
            continue
        name = os.path.basename(stem(f))
        if not specs.get(name, set()) - {f}:
            print(f"unused file (candidate): {f}")
    words = collections.Counter()
    for t in texts.values():
        words.update(re.findall(r"[A-Za-z_$][\w$]*", t))
    for f in sorted(texts):
        if ENTRY.search(f):
            continue
        own = collections.Counter(re.findall(r"[A-Za-z_$][\w$]*", texts[f]))
        for name in EXPORT.findall(texts[f]):
            if words[name] == own[name] and own[name] <= 1:
                print(f"unused export (candidate): {f}: {name}")


def classes(texts):
    seen = collections.defaultdict(collections.Counter)  # sorted string -> file -> count
    for f, t in texts.items():
        for s in CLASS.findall(t):
            parts = s.split()
            if len(parts) >= MIN_CLASSES:
                seen[" ".join(sorted(parts))][f] += 1
    rows = [(sum(c.values()), s, c) for s, c in seen.items() if len(c) >= 2]
    for total, s, c in sorted(rows, key=lambda r: (-r[0], r[1])):
        where = ", ".join(f"{f} ({n})" for f, n in sorted(c.items()))
        print(f"{total} copies in {len(c)} files: {s}\n  {where}")


def main(argv):
    root = argv[argv.index("--root") + 1] if "--root" in argv else "."
    rev = argv[argv.index("--rev") + 1] if "--rev" in argv else None
    cmd = next((a for a in argv if a in ("unused", "classes")), None)
    if not cmd:
        sys.exit(__doc__)
    texts = files(root, rev)
    print(f"# {cmd} at {rev or 'work tree'}: {len(texts)} source files")
    {"unused": unused, "classes": classes}[cmd](texts)


if __name__ == "__main__":
    main(sys.argv[1:])
