#!/usr/bin/env python3
"""List dated claims about tools that are due a re-check.

  python3 tools/stale-claims.py [--months 6]

A skill marks a fact that can rot (a version, a default, a flag) with
"checked YYYY-MM" (or YYYY-MM-DD). This prints every such mark older than
--months, so someone re-checks it against the real tool. Exit 1 when any is.
"""
import datetime
import pathlib
import re
import sys

months = int(sys.argv[sys.argv.index("--months") + 1]) if "--months" in sys.argv else 6
root = pathlib.Path(__file__).resolve().parent.parent / "skills"
today = datetime.date.today()
mark = re.compile(r"\b(?:checked|written)\s+(\d{4})-(\d{2})(?:-\d{2})?", re.I)
stale = 0
for f in sorted(root.rglob("*.md")):
    if "-workspace" in str(f) or "/evals/" in str(f):
        continue
    for i, line in enumerate(f.read_text().splitlines(), 1):
        for m in mark.finditer(line):
            age = (today.year - int(m[1])) * 12 + today.month - int(m[2])
            if age >= months:
                stale += 1
                print(f"{f.relative_to(root.parent)}:{i}: checked {m[1]}-{m[2]}, {age} months ago: re-check it")
print(f"{stale} stale claim(s)" if stale else "no stale claims")
sys.exit(1 if stale else 0)
