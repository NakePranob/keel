#!/usr/bin/env python3
"""Run a behavioural eval case from evals/ with plain `claude -p`.

  python3 tools/case_eval.py build-unit-no-structure [--runs 3]

For machines without `claude plugin eval` (it needs Claude Code 2.1.269+).
Per run: build the fixture in a fresh temp dir, run the prompt with this
repo loaded as a plugin, then grade. `tool_used` graders are checked by
regex over the stream (min/max count), `regex` graders over a file or the reply; `llm` graders are judged by a second
`claude -p` call with no tools. Prints a pass table per grader.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def split_grader(path):
    text = open(path, encoding="utf-8").read()
    _, front, body = text.split("---", 2)
    meta = {}
    for line in front.strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip("'\"")
    return meta, body.strip()


def clean_env():
    return {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}


def run_case(case, max_turns, timeout):
    case_dir = os.path.join(ROOT, "evals", case)
    prompt = open(os.path.join(case_dir, "prompt.md"), encoding="utf-8").read().strip()
    work = tempfile.mkdtemp(prefix="case-")
    subprocess.run(["bash", os.path.join(case_dir, "fixture.sh")], cwd=work, check=True,
                   stdout=subprocess.DEVNULL)
    cmd = ["claude", "-p", prompt, "--plugin-dir", ROOT, "--output-format", "stream-json",
           "--verbose", "--max-turns", str(max_turns), "--permission-mode", "acceptEdits",
           "--allowed-tools", "Read", "Glob", "Grep", "Skill", "Bash", "Write", "Edit"]
    try:
        out = subprocess.run(cmd, cwd=work, env=clean_env(), stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, timeout=timeout).stdout
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    uses, reply = [], ""
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for c in ev["message"]["content"]:
                if c["type"] == "tool_use":
                    uses.append((c["name"], json.dumps(c["input"])))
        elif ev.get("type") == "result":
            reply = str(ev.get("result") or "")
    return work, uses, reply


def judge(criterion, reply):
    q = ("You grade an AI agent's final reply against a criterion.\n\nCRITERION:\n%s\n\n"
         "REPLY:\n%s\n\nAnswer with exactly PASS or FAIL on the first line." % (criterion, reply or "(empty reply)"))
    out = subprocess.run(["claude", "-p", q, "--max-turns", "1"], env=clean_env(),
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300).stdout
    return out.strip().upper().startswith("PASS")


def regex_ok(meta, work, reply):
    m = re.search(r"path:\s*[\"']([^\"']+)", meta.get("target", ""))
    if m:
        try:
            text = open(os.path.join(work, m.group(1)), encoding="utf-8").read()
        except OSError:
            return False
    else:
        text = reply
    return re.search(meta["pattern"], text) is not None


def grade(case, work, uses, reply):
    results = {}
    gdir = os.path.join(ROOT, "evals", case, "graders")
    for name in sorted(os.listdir(gdir)):
        meta, body = split_grader(os.path.join(gdir, name))
        if meta.get("type") == "tool_used":
            rx = re.compile(meta["input_match"]) if "input_match" in meta else None
            n = sum(1 for t, inp in uses if t == meta["tool"] and (rx is None or rx.search(inp)))
            ok = n >= int(meta.get("min", 1)) and n <= int(meta.get("max", 10 ** 9))
        elif meta.get("type") == "regex":
            ok = regex_ok(meta, work, reply)
        else:
            ok = judge(body, reply)
        results[name[:-3]] = ok
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--dump", help="write each run's reply and grades to this folder")
    a = ap.parse_args()
    with ThreadPoolExecutor(max_workers=a.runs) as ex:
        runs = list(ex.map(lambda _: run_case(a.case, a.max_turns, a.timeout), range(a.runs)))
    table = {}
    for i, (work, uses, reply) in enumerate(runs):
        res = grade(a.case, work, uses, reply)
        for g, ok in res.items():
            table.setdefault(g, []).append(ok)
        if a.dump:
            os.makedirs(a.dump, exist_ok=True)
            with open(os.path.join(a.dump, "run%d.txt" % i), "w", encoding="utf-8") as f:
                f.write("GRADES %s\nTOOLS %s\n\n%s\n" % (json.dumps(res), " ".join(u[0] if u[0] != "Skill" else "Skill" + u[1][:60] for u in uses), reply))
    print("case %s, %d runs" % (a.case, a.runs))
    for g, oks in table.items():
        print("  %-24s %d/%d" % (g, sum(oks), len(oks)))
    sys.exit(0 if all(all(v) for v in table.values()) else 1)


if __name__ == "__main__":
    main()
