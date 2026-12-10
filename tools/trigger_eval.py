#!/usr/bin/env python3
"""Does a skill's description make Claude pick the skill?

  python3 tools/trigger_eval.py skills/build-unit --fixture <project dir> [--runs 2]

Reads <skill>/evals/trigger.json ([{"query", "should_trigger"}]), runs each
query with `claude -p` in a fresh copy of a real project, and counts a
trigger when the run calls Skill on the skill at any point before it ends.
--fixture is required: in an empty directory Claude answers "no codebase"
without calling a tool, and the run proves nothing.

Why not skill-creator's run_eval.py: it stops at the first tool call and
scores anything but Skill as "not triggered". In a real project Claude
looks around first (Bash, Read) and calls the skill a few tools later, so
that runner scored 0 for every query. It also runs in an empty directory,
where Claude answers "no codebase" without any tool.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def description(skill_dir):
    text = open(os.path.join(skill_dir, "SKILL.md"), encoding="utf-8").read()
    front = text.split("---", 2)[1]
    m = re.search(r"^description:\s*>?-?\s*\n((?:[ \t]+.*\n?)+)", front, re.M)
    if m:
        return " ".join(line.strip() for line in m.group(1).splitlines()).strip()
    return re.search(r"^description:\s*(.+)$", front, re.M).group(1).strip()


def run_one(query, name, desc, fixture, max_turns, timeout):
    """True when the run called Skill on this skill."""
    tag = "%s-skill-%s" % (name, uuid.uuid4().hex[:8])
    work = tempfile.mkdtemp(prefix="trigger-")
    try:
        shutil.copytree(fixture, work, dirs_exist_ok=True)
        cmds = os.path.join(work, ".claude", "commands")
        os.makedirs(cmds, exist_ok=True)
        with open(os.path.join(cmds, tag + ".md"), "w", encoding="utf-8") as f:
            f.write("---\ndescription: |\n  %s\n---\n\n# %s\n\nThis skill handles: %s\n" % (desc, name, desc))
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        cmd = ["claude", "-p", query, "--output-format", "stream-json", "--verbose",
               "--max-turns", str(max_turns)]
        try:
            out = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                 capture_output=True, text=True, timeout=timeout).stdout
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        for line in out.splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") != "assistant":
                continue
            for c in ev["message"].get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    called = str(c.get("input", {}).get("skill", ""))
                    # the injected copy, or the installed plugin's own skill (keel:<name>)
                    if tag in called or called.split(":")[-1] == name:
                        return True
        return False
    finally:
        shutil.rmtree(work, ignore_errors=True)


def evaluate(skill, fixture, runs=1, workers=6, max_turns=8, timeout=240):
    """Run one skill's trigger cases; returns the per-case hits and totals."""
    name = os.path.basename(skill.rstrip("/"))
    cases_path = os.path.join(skill, "evals", "trigger.json")
    cases = json.load(open(cases_path, encoding="utf-8"))
    desc = description(skill)
    jobs = [(c, r) for c in cases for r in range(runs)]
    with ThreadPoolExecutor(workers) as pool:
        hits = list(pool.map(lambda j: run_one(j[0]["query"], name, desc, fixture,
                                               max_turns, timeout), jobs))
    rows = []
    for i, c in enumerate(cases):
        n = sum(hits[i * runs:(i + 1) * runs])
        ok = (n * 2 > runs) == c["should_trigger"]
        rows.append({"query": c["query"], "should_trigger": c["should_trigger"],
                     "hits": n, "runs": runs, "ok": ok})
    return {"name": name, "skill": skill, "rows": rows,
            "passed": sum(r["ok"] for r in rows), "total": len(rows)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill")
    ap.add_argument("--fixture", required=True,
                    help="a real project to run the queries in; the query must have files to look at")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=240)
    a = ap.parse_args()
    skill = os.path.abspath(a.skill)
    if not os.path.isdir(a.fixture):
        sys.exit(f"--fixture {a.fixture} is not a directory: point it at a real project")
    result = evaluate(skill, a.fixture, a.runs, a.workers, a.max_turns, a.timeout)
    for r in result["rows"]:
        print("%s %d/%d want=%s  %s" % ("ok  " if r["ok"] else "FAIL", r["hits"], r["runs"],
                                        "yes" if r["should_trigger"] else "no ", r["query"][:70]))
    print("%s: %d/%d" % (result["name"], result["passed"], result["total"]))
    sys.exit(0 if result["passed"] == result["total"] else 1)


if __name__ == "__main__":
    main()
