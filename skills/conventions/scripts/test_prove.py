"""Self-check for prove.py: a fake project whose check is a 10-line script."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '''import os, sys
bad = [os.path.join(d, f) for d, _, fs in os.walk("src") for f in fs
       if "import other" in open(os.path.join(d, f)).read() and "public" not in f]
for b in bad: print("no-cross-import:", b)
sys.exit(1 if bad else 0)
'''


def project(rules):
    d = tempfile.mkdtemp()
    os.makedirs(f"{d}/src/a"); os.makedirs(f"{d}/.conventions")
    open(f"{d}/src/a/ok.txt", "w").write("hello\n")
    open(f"{d}/check.py", "w").write(CHECK)
    json.dump({"version": 1, "check": [sys.executable, "check.py"], "rules": rules}, open(f"{d}/.conventions/rules.json", "w"))
    return d


def prove(d, *args):
    r = subprocess.run([sys.executable, f"{HERE}/prove.py", "--root", d, *args], capture_output=True, text=True)
    return r.returncode, r.stdout


good = {"id": "no-cross-import", "violation": [{"path": "src/a/x.txt", "content": "import other\n"}],
        "legal": [{"path": "src/a/public.txt", "content": "import other\n"}]}

d = project([good])
code, out = prove(d); assert code == 0 and "caught" in out, out
assert not os.path.exists(f"{d}/src/a/x.txt"), "probe left behind in the real project"
code, out = prove(d, "--verify"); assert code == 0, out

# a check that never bites: violation passes
d = project([{**good, "violation": [{"path": "src/a/x.txt", "content": "fine\n"}]}])
code, out = prove(d); assert code == 1 and "passed the check" in out, out

# a legal file refused
d = project([{**good, "legal": [{"path": "src/a/y.txt", "content": "import other\n"}]}])
code, out = prove(d); assert code == 1 and "legal" in out, out

# no example and no reason
d = project([{"id": "x"}])
code, out = prove(d); assert code == 1 and "no violation example" in out, out

# not applicable passes; dropping a rule breaks --verify
d = project([good, {"id": "tenant", "notApplicable": "single tenant, ADR-0003"}])
code, _ = prove(d); assert code == 0
rules = json.load(open(f"{d}/.conventions/rules.json")); rules["rules"] = [good]
json.dump(rules, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
# deferred and proseOnly: listed under their own names, not failed, not caught
d = project([good, {"id": "paging", "deferred": "revisit past 200 rows, ADR-0005"}, {"id": "utc", "proseOnly": "no check sees time, ADR-0003"}])
code, out = prove(d); assert code == 0 and "paging: deferred: revisit" in out and "utc: prose only: no check" in out, out

# open: listed, not failed, not caught
d = project([good, {"id": "audit", "open": "QUESTIONS.md Q2"}])
code, out = prove(d); assert code == 0 and "audit: open: QUESTIONS.md Q2" in out, out
print("ok")
