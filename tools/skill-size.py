#!/usr/bin/env python3
"""Keep skill bodies readable: fail when one SKILL.md grows past a limit.

  python3 tools/skill-size.py [--max 20000] [--warn 12000]

A skill body is loaded when the skill runs, so a huge one crowds out the
task. References have no limit: they load only when that step needs them.
The limit is bytes, not tokens, to stay dependency-free.
"""
import argparse
import pathlib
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
    if bad:
        print("\nover %d bytes: %s" % (a.max, ", ".join(n for _, n in bad)))
        print("move detail to references/ and point to it from the step that needs it")
        sys.exit(1)
    print("\nall skill bodies under %d bytes" % a.max)


if __name__ == "__main__":
    main()
