#!/usr/bin/env python3
"""Keep skills readable: fail when a SKILL.md or its description is too long.

  python3 tools/skill-size.py [--max 20000] [--warn 12000]

A skill body is loaded when the skill runs, so a huge one crowds out the
task. References have no limit: they load only when that step needs them.
The limit is bytes, not tokens, to stay dependency-free.

A description is loaded in every session; the Agent Skills format allows 1024
characters, and `claude plugin validate` does not check it.
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=20000)
    ap.add_argument("--warn", type=int, default=12000)
    a = ap.parse_args()
    rows, bad = [], []
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        size = p.stat().st_size
        rows.append((size, p.parent.name))
        if size > a.max:
            bad.append((size, p.parent.name))
    for size, name in sorted(rows, reverse=True):
        mark = "FAIL" if size > a.max else ("warn" if size > a.warn else "ok")
        print("%-4s %6d  %s" % (mark, size, name))
    long = []
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        m = re.search(r"^description: >-\n((?:  .*\n)+)", p.read_text(), re.M)
        n = len(" ".join(m.group(1).split())) if m else 0
        if not 0 < n <= 1024:
            long.append("%s (%d)" % (p.parent.name, n))
    if long:
        print("\ndescription missing or over 1024 characters: %s" % ", ".join(long))
    if bad:
        print("\nover %d bytes: %s" % (a.max, ", ".join(n for _, n in bad)))
        print("move detail to references/ and point to it from the step that needs it")
    if bad or long:
        sys.exit(1)
    print("\nall skill bodies under %d bytes, descriptions under 1024 characters" % a.max)


if __name__ == "__main__":
    main()
