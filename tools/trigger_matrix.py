#!/usr/bin/env python3
"""Run every skill's trigger cases and report one table.

  python3 tools/trigger_matrix.py --fixture <project dir> [--runs 1]

Each skill that has `evals/trigger.json` is evaluated with the same method as
tools/trigger_eval.py: the description is injected as a command in a scratch
copy of a real project, and a run counts as a trigger when it calls that
skill. The table is what a rename decision uses: per-skill pass rate, false
triggers (should not fire but did) and misses (should fire but did not).

Exit status is 0 when every skill reaches --fail-under (default 0.8) and
every case ran; 1 otherwise. A skill that errors counts as 0.
"""
import argparse
import importlib.util
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_runner():
    path = os.path.join(ROOT, "tools", "trigger_eval.py")
    spec = importlib.util.spec_from_file_location("trigger_eval", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def skill_dirs(only=None):
    out = []
    for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        d = os.path.join(ROOT, "skills", name)
        if not os.path.isdir(d):
            continue
        if only and name not in only:
            continue
        if os.path.exists(os.path.join(d, "evals", "trigger.json")):
            out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", required=True, help="a real project with files to look at")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--max-turns", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--workers", type=int, default=4, help="parallel runs inside one skill")
    ap.add_argument("--jobs", type=int, default=3, help="skills evaluated in parallel")
    ap.add_argument("--skill", action="append", default=None, help="limit to a skill name (repeatable)")
    ap.add_argument("--fail-under", type=float, default=0.8)
    ap.add_argument("--joint", action="store_true",
                    help="inject ALL skills at once and print an NxN confusion matrix")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.fixture):
        sys.exit(f"--fixture {a.fixture} is not a directory: point it at a real project")
    fixture = os.path.abspath(a.fixture)
    runner = load_runner()
    skills = skill_dirs(a.skill)
    if not skills:
        sys.exit("no skill has evals/trigger.json")

    if a.joint:
        import shutil
        import subprocess
        import tempfile
        import uuid

        all_skills = skill_dirs()
        descs = {os.path.basename(s): runner.description(s) for s in all_skills}
        tags = {n: f"{n}-skill-{uuid.uuid4().hex[:6]}" for n in descs}
        confusion = {}
        misroutes = 0
        queries = []
        for s in skills:
            sname = os.path.basename(s)
            cases = json.load(open(os.path.join(s, "evals", "trigger.json"), encoding="utf-8"))
            for c in cases:
                if c.get("should_trigger"):
                    queries.append((sname, c["query"]))

        def run_joint(item):
            expected, query = item
            work = tempfile.mkdtemp(prefix="trigger-joint-")
            try:
                shutil.copytree(fixture, work, dirs_exist_ok=True)
                cmds = os.path.join(work, ".claude", "commands")
                os.makedirs(cmds, exist_ok=True)
                for n, desc in descs.items():
                    with open(os.path.join(cmds, tags[n] + ".md"), "w", encoding="utf-8") as f:
                        f.write("---\ndescription: |\n  %s\n---\n\n# %s\n\nThis skill handles: %s\n" % (desc, n, desc))
                env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
                cmd = ["claude", "-p", query, "--output-format", "stream-json", "--verbose",
                       "--max-turns", str(a.max_turns)]
                try:
                    out = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                         capture_output=True, text=True, timeout=a.timeout).stdout
                except subprocess.TimeoutExpired as e:
                    out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
                called = []
                for line in out.splitlines():
                    try:
                        ev = json.loads(line)
                    except ValueError:
                        continue
                    if ev.get("type") != "assistant":
                        continue
                    for c in ev["message"].get("content", []):
                        if c.get("type") == "tool_use" and c.get("name") == "Skill":
                            sk = str(c.get("input", {}).get("skill", ""))
                            for n, tag in tags.items():
                                if tag in sk or sk.split(":")[-1] == n:
                                    if n not in called:
                                        called.append(n)
                return expected, called[0] if called else "NONE", query
            finally:
                shutil.rmtree(work, ignore_errors=True)

        with ThreadPoolExecutor(a.workers) as pool:
            rows = list(pool.map(run_joint, queries))
        for exp, got, q in rows:
            confusion.setdefault(exp, {})
            confusion[exp][got] = confusion[exp].get(got, 0) + 1
            if got != exp:
                misroutes += 1
                print(f"MISROUTE expected={exp} got={got}: {q}")
        if a.json:
            print(json.dumps(confusion, indent=2, ensure_ascii=False))
        else:
            print("\nJoint confusion counts (expected -> {triggered: count}):")
            for exp in sorted(confusion):
                print(f"  {exp}: {confusion[exp]}")
        sys.exit(1 if misroutes else 0)

    def one(skill):
        try:
            return runner.evaluate(skill, fixture, a.runs, a.workers, a.max_turns, a.timeout)
        except Exception as e:  # a broken case is a failed skill, not a crash
            return {"name": os.path.basename(skill), "skill": skill, "error": str(e),
                    "rows": [], "passed": 0, "total": 0}

    with ThreadPoolExecutor(a.jobs) as pool:
        results = list(pool.map(one, skills))

    if a.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("%-12s %7s %5s %5s %7s  %s" % ("skill", "passed", "total", "rate", "false+/-", "status"))
        for r in results:
            total = r["total"]
            rate = (r["passed"] / total) if total else 0.0
            fp = sum(1 for x in r["rows"] if not x["should_trigger"] and x["hits"] * 2 > x["runs"])
            fn = sum(1 for x in r["rows"] if x["should_trigger"] and x["hits"] * 2 <= x["runs"])
            status = "error" if r.get("error") else ("ok" if rate >= a.fail_under else "below")
            print("%-12s %7d %5d %5.0f%% %4d/%-3d  %s" % (
                r["name"], r["passed"], total, rate * 100, fp, fn, status))
            if r.get("error"):
                print("  error: %s" % r["error"])
        failed = [r for r in results
                  if r.get("error") or (r["total"] and r["passed"] / r["total"] < a.fail_under)
                  or not r["total"]]
        print("\n%d/%d skills at or above %.0f%%" % (len(results) - len(failed), len(results), a.fail_under * 100))
        if failed:
            print("decide rename from the numbers above; do not rename on opinion")
    sys.exit(0 if all(not r.get("error") and r["total"] and
                      r["passed"] / r["total"] >= a.fail_under for r in results) else 1)


if __name__ == "__main__":
    main()
