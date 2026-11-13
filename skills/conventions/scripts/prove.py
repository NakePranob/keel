#!/usr/bin/env python3
"""Prove a project's checks bite. Knows no language and no tool.

Reads .conventions/rules.json:

  {"version": 1,
   "check": ["make", "check"],            # the project's own check command
   "rules": [
     {"id": "no-cross-module-import",
      "statement": "...",
      "enforcer": {"tool": "...", "version": "...", "docs": "...", "at": "..."},
      "violation": [{"path": "services/a/x.go", "content": "..."}],   # each must fail
      "legal":     [{"path": "services/a/y.go", "content": "..."}]},  # each must pass
     {"id": "...", "notApplicable": "why, and the ADR that says so"},
     {"id": "...", "deferred": "decided to wait; revisit when X, ADR-0005"},
     {"id": "...", "proseOnly": "decided, no check can see it, ADR-0003"},
     {"id": "...", "open": "undecided: QUESTIONS.md Q3"}]}

For each rule, in a scratch copy of the project: the clean tree passes; each
violation file, written alone, makes the check exit non-zero with output
naming the rule id and the file; each legal file, written alone, passes.
A rule with no violation, no notApplicable/deferred/proseOnly reason and no open
question fails; open, deferred and proseOnly rules are listed as such, never
as caught. Results go to
.conventions/coverage.json; --verify fails if a fresh run differs from it.

  prove.py [--root DIR] [--rule ID] [--verify]
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

HEAVY = {"node_modules", "vendor", ".venv", "venv", "target", "build", ".gradle", ".next", "Pods"}


def scratch(root):
    dst = tempfile.mkdtemp(prefix="prove-")
    for name in os.listdir(root):
        src, out = os.path.join(root, name), os.path.join(dst, name)
        if name == ".git":
            continue
        if name in HEAVY:  # ponytail: shared, not copied; probes never write there
            os.symlink(src, out)
        elif os.path.isdir(src):
            shutil.copytree(src, out, symlinks=True)
        else:
            shutil.copy2(src, out)
    return dst


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=isinstance(cmd, str))
    return r.returncode, r.stdout + r.stderr


def with_file(base, probe, cmd):
    path = os.path.join(base, probe["path"])
    existed = os.path.exists(path)
    old = open(path, "rb").read() if existed else None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(probe["content"])
    try:
        return run(cmd, base)
    finally:
        if existed:
            open(path, "wb").write(old)
        else:
            os.remove(path)


def prove(root, only=None):
    path = os.path.join(root, ".conventions/rules.json")
    if not os.path.exists(path):
        sys.exit(f"no {path}: run the conventions skill first")
    rules = json.load(open(path))
    cmd = rules.get("check")
    if not cmd:
        sys.exit("rules.json has no \"check\" command")
    base = scratch(root)
    try:
        code, out = run(cmd, base)
        result = {"clean": "pass" if code == 0 else "FAIL", "rules": {}}
        if code:
            print(out[-3000:])
            return result
        for r in rules.get("rules", []):
            rid = r["id"]
            if only and rid != only:
                continue
            if r.get("notApplicable"):
                result["rules"][rid] = "not applicable: " + r["notApplicable"]
                continue
            if r.get("deferred"):
                result["rules"][rid] = "deferred: " + r["deferred"]  # decided to wait; names when to revisit
                continue
            if r.get("proseOnly"):
                result["rules"][rid] = "prose only: " + r["proseOnly"]  # decided, no check can enforce it; listed, never "caught"
                continue
            if r.get("open") and not r.get("violation"):
                result["rules"][rid] = "open: " + r["open"]  # undecided, not enforced: listed, never passed off as done
                continue
            if not r.get("violation"):
                result["rules"][rid] = "FAIL: no violation example and no notApplicable, deferred, proseOnly or open reason"
                continue
            fails = []
            for p in r["violation"]:
                code, out = with_file(base, p, cmd)
                if code == 0:
                    fails.append(f"{p['path']} passed the check")
                elif rid not in out or os.path.basename(p["path"]) not in out:
                    fails.append(f"{p['path']} failed, but the output does not name both '{rid}' and the file")
            for p in r.get("legal", []):
                code, out = with_file(base, p, cmd)
                if code:
                    fails.append(f"legal {p['path']} was refused: {out.strip()[-300:]}")
            result["rules"][rid] = "FAIL: " + "; ".join(fails) if fails else "caught"
        return result
    finally:
        shutil.rmtree(base, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--rule")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    res = prove(root, a.rule)
    for rid, v in res["rules"].items():
        print(f"{rid}: {v}")
    print(f"clean tree: {res['clean']}")
    bad = res["clean"] != "pass" or any(v.startswith("FAIL") for v in res["rules"].values())
    manifest = os.path.join(root, ".conventions/coverage.json")
    if a.verify:
        old = json.load(open(manifest)) if os.path.exists(manifest) else None
        if old != res:
            print("coverage.json differs from this run: a rule was added, dropped or stopped being caught")
            bad = True
    elif not a.rule:
        json.dump(res, open(manifest, "w"), indent=2, sort_keys=True)
        open(manifest, "a").write("\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
