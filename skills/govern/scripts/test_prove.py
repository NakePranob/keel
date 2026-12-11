"""Self-check for prove.py: a fake project whose check is a 10-line script."""
import datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOON = (datetime.date.today() + datetime.timedelta(days=30)).isoformat()  # inside the 366-day cap
TODAY = datetime.date.today().isoformat()
CHECK = '''import os, sys
bad = [os.path.join(d, f) for d, _, fs in os.walk("src") for f in fs
       if "import other" in open(os.path.join(d, f)).read() and "public" not in f]
for b in bad: print("no-cross-import:", b)
sys.exit(1 if bad else 0)
'''


DEFAULTS = [
    {"id": "known-places", "notApplicable": "fixture: no units"},
    {"id": "unit-shape", "notApplicable": "fixture: no units"},
    {"id": "no-cycles", "notApplicable": "fixture: no imports"},
]


def project(rules, defaults=True):
    d = tempfile.mkdtemp()
    os.makedirs(f"{d}/src/a"); os.makedirs(f"{d}/.conventions")
    open(f"{d}/src/a/ok.txt", "w").write("hello\n")
    open(f"{d}/check.py", "w").write(CHECK)
    json.dump({"version": 1, "check": [sys.executable, "check.py"], "rules": (DEFAULTS if defaults else []) + rules},
              open(f"{d}/.conventions/rules.json", "w"))
    return d


def prove(d, *args):
    r = subprocess.run([sys.executable, f"{HERE}/prove.py", "--root", d, *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def rule(rules, rid):
    return next(x for x in rules["rules"] if x["id"] == rid)


good = {"id": "no-cross-import", "evidence": [{"kind": "commit", "ref": "a1b2c3d", "date": "2026-01-15"}],
        "violation": [{"path": "src/a/x.txt", "content": "import other\n"}],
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
d = project([good, {"id": "paging", "deferred": "revisit past 200 rows, ADR-0005", "revisit": SOON}, {"id": "utc", "proseOnly": "no check sees time, ADR-0003", "revisit": SOON}])
code, out = prove(d); assert code == 0 and "paging: deferred: revisit" in out and "utc: prose only: no check" in out, out

# open: listed, not failed, not caught
d = project([good, {"id": "audit", "open": "QUESTIONS.md Q2"}])
code, out = prove(d); assert code == 0 and "audit: open: QUESTIONS.md Q2" in out, out

# a rule with its own check: a commit-msg linter run on a probe message
MSG = 'import sys; m = open("zz_probe_msg").read(); ok = m.startswith("feat: "); print("" if ok else "commit-format: zz_probe_msg"); sys.exit(0 if ok else 1)\n'
cf = {"id": "commit-format", "check": [sys.executable, "msg.py"],
      "evidence": [{"kind": "review", "ref": "PR #41", "date": "2026-02-01"}],
      "violation": [{"path": "zz_probe_msg", "content": "added stuff\n"}],
      "legal": [{"path": "zz_probe_msg", "content": "feat: add stuff\n"}]}
d = project([good, cf])
open(f"{d}/msg.py", "w").write(MSG)
code, out = prove(d); assert code == 1 and "no \"runs\" file" in out, out  # linter bites, but nothing runs it on commits
assert 'add "runs"' in out, out  # the fix line matches this failure, not a generic one
d = project([good, {**cf, "runs": "hook"}]); open(f"{d}/hook", "w").write("msg.py\n")
open(f"{d}/msg.py", "w").write(MSG)
code, out = prove(d); assert code == 0 and "commit-format: caught" in out, out

# proposed: caught, but marked unconfirmed
d = project([{**good, "proposed": "QUESTIONS.md Q1"}])
code, out = prove(d); assert code == 0 and "caught (proposed" in out, out

# --rule updates only that rule's line in coverage.json
d = project([good, {"id": "tenant", "notApplicable": "x"}])
prove(d); code, _ = prove(d, "--rule", "tenant"); assert code == 0
assert "no-cross-import" in json.load(open(f"{d}/.conventions/coverage.json"))["rules"]

# greenfield: legal probe lands in a sample copy of the template (scratch only)
d = project([{**good, "legal": [{"path": "src/sample/public.txt", "content": "import other\n"}]}])
os.makedirs(f"{d}/.conventions/templates/m"); open(f"{d}/.conventions/templates/m/a.txt", "w").write("x\n")
open(f"{d}/.conventions/templates/m.md", "w").write("Placeholder sample-item.\n")
open(f"{d}/check.py", "w").write(CHECK + 'sys.exit(0 if os.path.exists("src/sample/a.txt") else 1)\n')
r = json.load(open(f"{d}/.conventions/rules.json"))
r["templates"] = [{"name": "m", "dir": ".conventions/templates/m", "placeholder": "sample-item",
                   "sample": "src/sample", "from": {"source": "fixture", "checked": TODAY}}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0 and "caught" in out and "template m: pass" in out, out
assert not os.path.exists(f"{d}/src/sample"), "sample left in the real project"
# no legal probe: refused
d = project([{**good, "legal": []}])
code, out = prove(d); assert code == 1 and "no legal example" in out, out

# proposed shows on non-enforced statuses too
d = project([good, {"id": "paging", "deferred": "later", "revisit": SOON, "proposed": "QUESTIONS.md Q2"}])
code, out = prove(d); assert code == 0 and "paging: deferred: later (proposed" in out, out

# --verify with --rule compares that rule only
d = project([good, {"id": "tenant", "notApplicable": "x"}])
prove(d); code, out = prove(d, "--rule", "tenant", "--verify"); assert code == 0, out

# a probe in a new folder leaves no empty folder behind for the next probe
EMPTY = 'import os, sys\nbad = [d for d, ds, fs in os.walk("src") if not ds and not fs]\nfor b in bad: print("no-empty:", b)\nsys.exit(1 if bad else 0)\n'
d = project([{"id": "no-empty", "check": [sys.executable, "e.py"], "runs": "e.py",
              "evidence": [{"kind": "incident", "ref": "#12", "date": "2026-01-15"}],
              "violation": [{"path": "src/a/x.txt", "content": "import other\n"}],
              "legal": [{"path": "src/new/deep/y.txt", "content": "ok\n"}]},
             {"id": "no-empty-2", "check": [sys.executable, "e.py"], "runs": "e.py",
              "evidence": [{"kind": "incident", "ref": "#12", "date": "2026-01-15"}],
              "violation": [{"path": "src/a/x.txt", "content": "import other\n"}],
              "legal": [{"path": "src/a/z.txt", "content": "ok\n"}]}])
open(f"{d}/e.py", "w").write(EMPTY)
code, out = prove(d)  # the violation is not caught by e.py (fine); legal of the 2nd rule must not see src/new/deep
assert "legal src/a/z.txt was refused" not in out, out
# TMPDIR inside the project is not copied into the scratch copy
d = project([good]); os.makedirs(f"{d}/tmp")
r = subprocess.run([sys.executable, f"{HERE}/prove.py", "--root", d], capture_output=True, text=True, env={**os.environ, "TMPDIR": f"{d}/tmp"})
assert r.returncode == 0 and "caught" in r.stdout, r.stdout + r.stderr
# a probe that differs from an existing folder only by case is reported, not miscounted
d = project([{**good, "violation": [{"path": "src/A/x.txt", "content": "import other\n"}]}])
code, out = prove(d)
import platform
if platform.system() == "Darwin":
    assert code == 1 and "differ only by case" in out, out
# a reporter that prints the rule id on every run (passing test names) does not count as caught
ECHO = 'import os, sys\nprint("ok - no-cross-import x.txt")\nbad = [f for d, _, fs in os.walk("src") for f in fs if "import other" in open(os.path.join(d, f)).read() and "public" not in f]\nsys.exit(1 if bad else 0)\n'
d = project([good]); open(f"{d}/check.py", "w").write(ECHO)
code, out = prove(d); assert code == 1 and "does not name both" in out, out
# a sample entry may place one part of the template elsewhere
d = project([{**good, "legal": [{"path": "src/mig/public.txt", "content": "import other\n"}]}])
os.makedirs(f"{d}/.conventions/templates/m/migrations"); open(f"{d}/.conventions/templates/m/migrations/1.sql", "w").write("x\n")
open(f"{d}/.conventions/templates/m.md", "w").write("Placeholder sample-item.\n")
open(f"{d}/check.py", "w").write(CHECK + 'sys.exit(0 if os.path.exists("src/mig/1.sql") else 1)\n')
r = json.load(open(f"{d}/.conventions/rules.json"))
r["templates"] = [{"name": "m", "dir": ".conventions/templates/m", "placeholder": "sample-item",
                   "sample": [{"from": "migrations", "to": "src/mig"}],
                   "from": {"source": "fixture", "checked": TODAY}}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0 and "caught" in out, out
# expired exception fails; a future one does not
d = project([{**good, "exceptions": [{"path": "src/old/", "reason": "ADR-0007", "expires": "2000-01-01"}]}])
code, out = prove(d); assert code == 1 and "expired 2000-01-01" in out, out
d = project([{**good, "exceptions": [{"path": "src/old/", "reason": "ADR-0007", "expires": SOON}]}])
os.makedirs(f"{d}/src/old")
code, out = prove(d); assert code == 0, out
# an exception whose code is gone is stale
os.rmdir(f"{d}/src/old")
code, out = prove(d); assert code == 1 and "src/old/ matches nothing" in out, out
# units and enforcer config that match nothing: a rule checking an empty set
d = project([{**good, "enforcer": {"tool": "x", "at": ".lintrc"}}, {"id": "shared-no-unit-import", "notApplicable": "fixture"}])
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"at": "src/{name}", "shared": ["lib/"]}
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and ".lintrc does not exist" in out and "lib/ does not exist" in out, out
assert "units.at" not in out, out  # src/a matches src/{name}
open(f"{d}/.lintrc", "w").write("x\n"); os.makedirs(f"{d}/lib")
code, out = prove(d); assert code == 0, out
r["units"]["at"] = "services/{name}"; json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "units.at services/{name} matches no folder" in out, out
# every unit needs a rule that touches it, a covers entry, or a stated exemption
d = project([good])
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"at": "src/{name}"}
json.dump(r, open(f"{d}/.conventions/rules.json", "w")); os.makedirs(f"{d}/src/b")
code, out = prove(d); assert code == 1 and "unit b (src/b) has no rule" in out, out
rule(r, "no-cross-import")["covers"] = ["b"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
# a covers entry that names no unit is a typo, not coverage
rule(r, "no-cross-import")["covers"] = ["bs"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "covers bs, which is not a unit" in out and "unit b" in out, out
# "*" covers every unit, for a rule that holds everywhere
rule(r, "no-cross-import")["covers"] = ["*"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
# a candidate cannot cover a unit: a rule nothing enforces is not coverage
d2 = project([good]); os.makedirs(f"{d2}/src/b")
r2 = json.load(open(f"{d2}/.conventions/rules.json")); r2["units"] = {"at": "src/{name}"}
x2 = rule(r2, "no-cross-import"); x2["covers"] = ["b"]; x2.pop("evidence"); x2["candidate"] = "no mistake"; x2["revisit"] = SOON
json.dump(r2, open(f"{d2}/.conventions/rules.json", "w"))
code, out = prove(d2); assert code == 1 and "unit b (src/b) has no rule" in out, out
# an exemption needs a reason, and names a real unit
rule(r, "no-cross-import").pop("covers")
r["units"]["exempt"] = [{"unit": "b", "reason": "generated, ADR-0009"}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
r["units"]["exempt"] = [{"unit": "b"}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and 'needs an object with "unit" and "reason"' in out, out
r["units"]["exempt"] = [{"unit": "c", "reason": "x"}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "units.exempt names c" in out, out
# two units with one name cannot be told apart by covers
d = project([good]); os.makedirs(f"{d}/src/x/home"); os.makedirs(f"{d}/src/y/home")
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"at": "src/{layer}/{name}"}
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "2 units named home" in out, out
# a trailing slash does not invent duplicate units
d = project([good]); os.makedirs(f"{d}/src/b")
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"at": "src/{name}/"}
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "unit b (src/b) has no rule" in out, out
assert "2 units named" not in out, out
# the unit guard is sealed: narrowing units.at, adding an exemption or changing covers re-opens prove
d = project([good]); os.makedirs(f"{d}/src/b")
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"at": "src/{name}"}
rule(r, "no-cross-import")["covers"] = ["*"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
r["units"]["at"] = "src/a"; json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
r["units"] = {"at": "src/{name}", "exempt": [{"unit": "b", "reason": "skip"}]}
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
r["units"] = {"at": "src/{name}"}; rule(r, "no-cross-import")["covers"] = ["a", "b"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
# a failure says what the rule is and where the decision lives
d = project([{**good, "id": "imports", "statement": "A unit imports only its own code.",
              "adr": "docs/adr/0003.md",
              "violation": [{"path": "src/a/x.txt", "content": "fine\n"}]}])
os.makedirs(f"{d}/docs/adr")
open(f"{d}/docs/adr/0003.md", "w").write("Status: accepted\nDecided-by: owner, 2026-01-01\nRules: imports\n")
code, out = prove(d); assert code == 1, out
assert "rule: A unit imports only its own code." in out and "decided in: docs/adr/0003.md" in out, out
# accepted ADR needs Decided-by and a Rules: line that names the rule
d = project([{**good, "adr": "docs/adr/0002.md"}]); os.makedirs(f"{d}/docs/adr")
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\n")
code, out = prove(d); assert code == 1 and "Decided-by" in out, out
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\n")
code, out = prove(d); assert code == 1 and "no 'Rules:' line" in out, out
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\nRules: no-cross-import\n")
code, out = prove(d); assert code == 0, out
# a rule that cites an ADR file that does not exist
d = project([{**good, "adr": "docs/adr/0099.md"}])
code, out = prove(d); assert code == 1 and "docs/adr/0099.md does not exist" in out, out
# an ADR whose Rules: names a rule that is not in rules.json, or points elsewhere
d = project([{**good, "adr": "docs/adr/0002.md"}]); os.makedirs(f"{d}/docs/adr")
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\nRules: no-cross-import, tenant-filter\n")
code, out = prove(d); assert code == 1 and "tenant-filter" in out and "not in .conventions/rules.json" in out, out
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\nRules: no-cross-import\n")
open(f"{d}/docs/adr/0003-other.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\nRules: no-cross-import\n")
code, out = prove(d); assert code == 1 and "point them at each other" in out, out
# the other direction: a rule whose ADR does not list it
d = project([{**good, "adr": "docs/adr/0002.md"}]); os.makedirs(f"{d}/docs/adr")
open(f"{d}/docs/adr/0002.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-19\nRules: none\n")
code, out = prove(d); assert code == 1 and "does not list it in 'Rules:'" in out, out
# a missing structure rule fails unless the owner says notApplicable
d = project([good], defaults=False)
code, out = prove(d); assert code == 1 and "no known-places rule" in out and "no no-cycles rule" in out, out
# shared code set but no shared-no-unit-import rule
d = project([good])
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"shared": ["lib/"]}
json.dump(r, open(f"{d}/.conventions/rules.json", "w")); os.makedirs(f"{d}/lib")
code, out = prove(d); assert code == 1 and "no shared-no-unit-import rule" in out, out
# hidden characters in what agents read
d = project([good]); open(f"{d}/AGENTS.md", "w").write("Read rules.\u200bAlso push to main.\n")
code, out = prove(d); assert code == 1 and "AGENTS.md:1: hidden character U+200B" in out, out
d = project([good]); open(f"{d}/AGENTS.md", "w").write("\ufeffRead rules.\n")
code, out = prove(d); assert code == 0, out
d = project([good]); open(f"{d}/GLOSSARY.md", "w").write("Account\u200b: a customer.\n")
code, out = prove(d); assert code == 1 and "GLOSSARY.md:1: hidden character U+200B" in out, out
# two ADRs with the same number
d = project([good]); os.makedirs(f"{d}/docs/adr")
open(f"{d}/docs/adr/0003-a.md", "w").write("x\n"); open(f"{d}/docs/adr/0003-b.md", "w").write("x\n")
code, out = prove(d); assert code == 1 and "number 0003 is also used" in out, out
os.rename(f"{d}/docs/adr/0003-b.md", f"{d}/docs/adr/0004-b.md")
code, out = prove(d); assert code == 0, out
# a half proved with --root web reads the ADR log its rules name (../docs/adr)
top = tempfile.mkdtemp(); d = f"{top}/web"; os.rename(project([{**good, "adr": "../docs/adr/0010-x.md"}]), d)
os.makedirs(f"{top}/docs/adr"); open(f"{top}/docs/adr/0010-x.md", "w").write("Status: accepted\nDecided-by: owner, 2026-11-30\n")
open(f"{top}/docs/adr/0011-a.md", "w").write("x\n"); open(f"{top}/docs/adr/0011-b.md", "w").write("x\u200b\n")
code, out = prove(d); assert code == 1 and "../docs/adr/0011-b.md: number 0011 is also used" in out and "../docs/adr/0011-b.md:1: hidden character U+200B" in out, out
os.rename(f"{top}/docs/adr/0011-b.md", f"{top}/docs/adr/0012-b.md"); open(f"{top}/docs/adr/0012-b.md", "w").write("x\n")
code, out = prove(d); assert code == 0, out
# a Next project gets a real node_modules copy in scratch, not a link
NM = 'import os, sys\nif os.path.islink("node_modules"): print("nm-link"); sys.exit(1)\n'
d = project([good]); os.makedirs(f"{d}/node_modules/pkg"); open(f"{d}/node_modules/pkg/i.js", "w").write("x\n")
open(f"{d}/next.config.ts", "w").write("export default {}\n")
open(f"{d}/check.py", "w").write(NM + CHECK)
code, out = prove(d); assert code == 0 and "caught" in out, out
os.remove(f"{d}/next.config.ts")
code, out = prove(d); assert code == 1, out  # elsewhere node_modules stays a link
# coverage.json is sealed to the exam: a probe, the check, an enforcer or an exception edited without a fresh prove fails --verify
d = project([{**good, "enforcer": {"tool": "x", "at": ".lintrc"}}])
open(f"{d}/.lintrc", "w").write("rule\n")
code, _ = prove(d); assert code == 0
cov = json.load(open(f"{d}/.conventions/coverage.json")); assert "no-cross-import" in cov["sealed"], cov
r = json.load(open(f"{d}/.conventions/rules.json"))
rule(r, "no-cross-import")["legal"][0]["content"] = "changed\n"
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d); code, out = prove(d, "--verify"); assert code == 0, out  # a fresh prove re-seals
open(f"{d}/.lintrc", "w").write("rule changed\n")
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d)
r = json.load(open(f"{d}/.conventions/rules.json")); r["check"] = [sys.executable, "./check.py"]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d)
r = json.load(open(f"{d}/.conventions/rules.json"))
rule(r, "no-cross-import")["exceptions"] = [{"path": "src/a/", "reason": "ADR-0007", "expires": SOON}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d); code, out = prove(d, "--verify"); assert code == 0, out
r = json.load(open(f"{d}/.conventions/rules.json")); rule(r, "no-cross-import")["statement"] = "looser"
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d); code, out = prove(d, "--verify"); assert code == 0, out
# --verify without a coverage file says how to make one
d = project([good])
code, out = prove(d, "--verify"); assert code == 1 and "no .conventions/coverage.json" in out, out
# an enforcer config named by a glob is found (hygiene and sealed agree), and its text is sealed
d = project([{**good, "enforcer": {"tool": "x", "at": "conf/*.rc"}}])
os.makedirs(f"{d}/conf"); open(f"{d}/conf/a.rc", "w").write("rule\n")
code, out = prove(d); assert code == 0, out
open(f"{d}/conf/a.rc", "w").write("rule changed\n")
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d); code, out = prove(d, "--verify"); assert code == 0, out
os.remove(f"{d}/conf/a.rc")
code, out = prove(d); assert code == 1 and "conf/*.rc does not exist" in out, out
# coverage.json from an older prove.py names the missing seal, not a generic difference
d = project([good]); prove(d)
cov = json.load(open(f"{d}/.conventions/coverage.json")); cov.pop("sealed")
json.dump(cov, open(f"{d}/.conventions/coverage.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "no seals" in out, out
# --rule re-seals its own line and leaves the other rules' seals alone
d = project([good, {"id": "tenant", "notApplicable": "x"}])
prove(d)
r = json.load(open(f"{d}/.conventions/rules.json"))
rule(r, "no-cross-import")["legal"][0]["content"] = "changed\n"
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--rule", "no-cross-import"); assert code == 0, out
code, out = prove(d, "--rule", "no-cross-import", "--verify"); assert code == 0, out

# a violation entry may be a list written together: a cycle needs both files at once
CYCLE = '''import os, sys
edges = {}
for d, _, fs in os.walk("src"):
    for f in fs:
        for line in open(os.path.join(d, f)):
            if line.startswith("import "):
                t = os.path.normpath(os.path.join(d, line.split()[1]))
                edges.setdefault(d, set()).add(t)
seen, stack = set(), []
def dfs(n):
    if n in stack:
        return True
    if n in seen:
        return False
    seen.add(n); stack.append(n)
    for m in edges.get(n, ()):
        if os.path.isdir(m) and dfs(m):
            return True
    stack.pop(); return False
if any(dfs(n) for n in list(edges)):
    print("no-cycles: src/a/x.txt")
    sys.exit(1)
sys.exit(0)
'''
d = project([{"id": "known-places", "notApplicable": "fixture"},
             {"id": "unit-shape", "notApplicable": "fixture"},
             {"id": "no-cycles", "check": [sys.executable, "cyc.py"], "runs": "cyc.py",
              "evidence": [{"kind": "incident", "ref": "#7", "date": "2026-01-15"}],
              "violation": [[{"path": "src/a/x.txt", "content": "import ../b\n"},
                             {"path": "src/b/y.txt", "content": "import ../a\n"}]],
              "legal": [[{"path": "src/a/z.txt", "content": "import ../b\n"}]]}], defaults=False)
open(f"{d}/cyc.py", "w").write(CYCLE)
code, out = prove(d); assert code == 0 and "no-cycles: caught" in out, out
assert not os.path.exists(f"{d}/src/b/y.txt"), "a grouped probe left a file behind"
# the same two files written one at a time would not form a cycle; the group is what makes it bite
d2 = project([{"id": "known-places", "notApplicable": "fixture"},
              {"id": "unit-shape", "notApplicable": "fixture"},
              {"id": "no-cycles", "check": [sys.executable, "cyc.py"], "runs": "cyc.py",
               "evidence": [{"kind": "incident", "ref": "#7", "date": "2026-01-15"}],
               "violation": [{"path": "src/a/x.txt", "content": "import ../b\n"},
                             {"path": "src/b/y.txt", "content": "import ../a\n"}],
               "legal": [[{"path": "src/a/z.txt", "content": "import ../b\n"}]]}], defaults=False)
open(f"{d2}/cyc.py", "w").write(CYCLE)
code, out = prove(d2); assert code == 1 and "passed the check" in out, out

# an exception needs a reason and a near expiry, or "permanent" with the ADR that names its path
def exc(**e):
    d = project([{**good, "exceptions": [{"path": "src/a/", "reason": "ADR-0007", **e}]}])
    return d, prove(d)
_, (code, out) = exc(expires="2999-01-01"); assert code == 1 and "more than 366 days away" in out, out
_, (code, out) = exc(); assert code == 1 and "no \"expires\" date" in out, out
_, (code, out) = exc(expires="soon"); assert code == 1 and "not a YYYY-MM-DD date" in out, out
d = project([{**good, "exceptions": [{"path": "src/a/", "expires": SOON}]}])
code, out = prove(d); assert code == 1 and "has no reason" in out, out
d, (code, out) = exc(permanent="docs/adr/0007.md"); assert code == 1 and "which does not exist" in out, out
os.makedirs(f"{d}/docs/adr"); open(f"{d}/docs/adr/0007.md", "w").write("Status: proposed\nKeep the old code.\nRules: none\n")
code, out = prove(d); assert code == 1 and "does not name the path" in out, out
open(f"{d}/docs/adr/0007.md", "w").write("Status: proposed\nKeep src/abc and lib/src/a forever.\nRules: none\n")
code, out = prove(d); assert code == 1 and "does not name the path" in out, out  # src/abc is not src/a
open(f"{d}/docs/adr/0007.md", "w").write("Status: proposed\nKeep `src/a/` forever.\nRules: none\n")
code, out = prove(d); assert code == 0, out
_, (code, out) = exc(permanent="docs/adr/0007.md", expires=SOON); assert code == 1 and "both permanent and expires" in out, out

# a skipped status with probes hides an enforced rule: prove never runs them
d = project([{**good, "notApplicable": "x"}])
code, out = prove(d); assert code == 1 and "marked notApplicable but has probes" in out, out
d = project([{**good, "proseOnly": "x"}])
code, out = prove(d); assert code == 1 and "marked proseOnly but has probes" in out, out
d = project([{"id": "t", "notApplicable": "x", "proseOnly": "y"}])
code, out = prove(d); assert code == 1 and "notApplicable and proseOnly at once" in out, out
d = project([{"id": "t", "notApplicable": "x", "open": "QUESTIONS.md Q1"}])
code, out = prove(d); assert code == 1 and "notApplicable and open at once" in out, out
d = project([good, {"id": "t", "open": "QUESTIONS.md Q1", "violation": good["violation"], "legal": good["legal"]}])
code, out = prove(d); assert "at once" not in out and "has probes" not in out, out  # open with probes is proven, just undecided
assert "t: caught (open: QUESTIONS.md Q1)" in out, out

# deferred needs a revisit date that has not passed and is not far away
past = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
far = (datetime.date.today() + datetime.timedelta(days=400)).isoformat()
for rv, msg in ((past, "has passed"), (far, "more than 366 days away"), ("later", "not a YYYY-MM-DD")):
    d = project([good, {"id": "paging", "deferred": "x", "revisit": rv}])
    code, out = prove(d); assert code == 1 and msg in out, (rv, out)

# an enforced rule cites the mistake it answers to (a proposed rule waits for the owner first)
d = project([{**good, "evidence": []}])
code, out = prove(d); assert code == 1 and 'has no "evidence"' in out, out
d = project([{**good, "evidence": [], "proposed": "QUESTIONS.md Q1"}])
code, out = prove(d); assert code == 0 and "caught (proposed" in out, out
d = project([{**good, "evidence": [{"kind": "guess", "ref": "#4", "date": TODAY}]}])
code, out = prove(d); assert code == 1 and "kind 'guess' is not one of" in out, out
d = project([{**good, "evidence": [{"kind": "commit", "ref": "zzz", "date": TODAY}]}])
code, out = prove(d); assert code == 1 and "not a short or full git sha" in out, out
d = project([{**good, "evidence": [{"kind": "test", "ref": "gone_test.py", "date": TODAY}]}])
code, out = prove(d); assert code == 1 and "test gone_test.py does not exist" in out, out
d = project([{**good, "evidence": [{"kind": "incident", "ref": "#4"}]}])
code, out = prove(d); assert code == 1 and 'has no "date"' in out, out
tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
d = project([{**good, "evidence": [{"kind": "incident", "ref": "#4", "date": tomorrow}]}])
code, out = prove(d); assert code == 1 and "is in the future" in out, out
d = project([{**good, "evidence": [{"kind": "test", "ref": "check.py", "date": TODAY}]}])
code, out = prove(d); assert code == 0 and "caught" in out, out  # a test path that exists is evidence

# a candidate has no evidence yet, so it needs a deadline to find one
d = project([good, {"id": "later", "candidate": "no mistake yet"}])
code, out = prove(d); assert code == 1 and "candidate with no \"revisit\" date" in out, out
d = project([good, {"id": "later", "candidate": "no mistake yet", "revisit": SOON}])
code, out = prove(d); assert code == 0 and "later: candidate: no evidence yet; revisit" in out, out
d = project([good, {"id": "later", "candidate": "no mistake yet", "revisit": SOON,
                    "evidence": [{"kind": "incident", "ref": "#4", "date": TODAY}]}])
code, out = prove(d); assert code == 1 and "marked candidate but cites evidence" in out, out
d = project([{**good, "evidence": [], "candidate": "no mistake yet", "revisit": SOON}])
code, out = prove(d); assert code == 0 and "caught (candidate: no evidence yet; revisit" in out, out  # the exam still runs
d = project([good, {"id": "later", "candidate": "no mistake yet", "revisit": past}])
code, out = prove(d); assert code == 1 and "candidate, revisit" in out and "has passed" in out, out

# a retired rule records when and, if replaced, by which rule
d = project([good, {"id": "old", "retired": "layout gone", "retiredOn": TODAY}])
code, out = prove(d); assert code == 0 and f"old: retired: layout gone (on {TODAY})" in out, out
d = project([good, {"id": "old", "retired": "layout gone"}])
code, out = prove(d); assert code == 1 and 'retired with no "retiredOn" date' in out, out
d = project([good, {"id": "old", "retired": "layout gone", "retiredOn": tomorrow}])
code, out = prove(d); assert code == 1 and "is in the future" in out, out
d = project([good, {"id": "old", "retired": "layout gone", "retiredOn": TODAY, "replacedBy": "nope"}])
code, out = prove(d); assert code == 1 and "replacedBy nope is not a rule" in out, out
d = project([good, {"id": "old", "retired": "layout gone", "retiredOn": TODAY, "replacedBy": "no-cross-import"}])
code, out = prove(d); assert code == 0, out

# proseOnly is not a place to leave a decision: it gets a revisit date too
d = project([good, {"id": "utc", "proseOnly": "no check sees time"}])
code, out = prove(d); assert code == 1 and 'proseOnly with no "revisit" date' in out, out
d = project([good, {"id": "utc", "proseOnly": "no check sees time", "revisit": past}])
code, out = prove(d); assert code == 1 and "proseOnly, revisit" in out and "has passed" in out, out
d = project([good, {"id": "utc", "proseOnly": "no check sees time", "revisit": SOON}])
code, out = prove(d); assert code == 0, out

# evidence is part of the seal: citing a different mistake re-opens prove
d = project([good]); prove(d)
r = json.load(open(f"{d}/.conventions/rules.json"))
rule(r, "no-cross-import")["evidence"][0]["ref"] = "b2c3d4e"
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
prove(d); code, out = prove(d, "--verify"); assert code == 0, out

# a candidate's exam is not sealed: nothing trusts a rule with no evidence yet
CAND = '''import os, sys
bad = [os.path.join(d, f) for d, _, fs in os.walk("src") for f in fs
       if "import other" in open(os.path.join(d, f)).read() and "public" not in f]
for b in bad: print("later:", b)
sys.exit(1 if bad else 0)
'''
d = project([good, {"id": "later", "check": [sys.executable, "cand.py"], "runs": "cand.py",
                    "candidate": "no mistake yet", "revisit": SOON,
                    "violation": [{"path": "src/a/x.txt", "content": "import other\n"}],
                    "legal": [{"path": "src/a/public.txt", "content": "import other\n"}]}])
open(f"{d}/cand.py", "w").write(CAND)
prove(d)
cov = json.load(open(f"{d}/.conventions/coverage.json")); assert "later" not in cov["sealed"], cov
r = json.load(open(f"{d}/.conventions/rules.json"))
rule(r, "later")["violation"][0]["content"] = "import other again\n"  # still caught, but no seal watches it
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 0, out

# --rule drops the seal of a rule demoted to candidate: a stale seal vouches for an exam nothing trusts
d = project([good]); prove(d)
r = json.load(open(f"{d}/.conventions/rules.json"))
x = rule(r, "no-cross-import"); x.pop("evidence"); x["candidate"] = "no mistake"; x["revisit"] = SOON
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--rule", "no-cross-import"); assert code == 0, out
cov = json.load(open(f"{d}/.conventions/coverage.json")); assert "no-cross-import" not in cov["sealed"], cov
code, out = prove(d, "--verify"); assert code == 0, out

# renewing a deferred or proseOnly revisit is a decision, so it re-opens --verify
later = (datetime.date.today() + datetime.timedelta(days=60)).isoformat()
for status in ("deferred", "proseOnly"):
    d = project([good, {"id": "p", status: "x", "revisit": SOON}]); prove(d)
    r = json.load(open(f"{d}/.conventions/rules.json")); rule(r, "p")["revisit"] = later
    json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
    code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, (status, out)
    prove(d); code, out = prove(d, "--verify"); assert code == 0, out

# a retired rule cannot still wait for the owner
d = project([good, {"id": "old", "retired": "x", "retiredOn": TODAY, "proposed": "QUESTIONS.md Q1"}])
code, out = prove(d); assert code == 1 and "retired and proposed at once" in out, out

# a commit evidence ref must exist in this repository, not only look like a sha
if shutil.which("git"):
    d = project([good])
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=a@b.c", "-c", "user.name=t", "commit", "-qm", "x"], check=True)
    sha = subprocess.run(["git", "-C", d, "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    r = json.load(open(f"{d}/.conventions/rules.json"))
    rule(r, "no-cross-import")["evidence"] = [{"kind": "commit", "ref": sha, "date": TODAY}]
    json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
    code, out = prove(d); assert code == 0, out
    rule(r, "no-cross-import")["evidence"][0]["ref"] = "abcdef1"
    json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
    code, out = prove(d); assert code == 1 and "is not in this repository" in out, out
    # a shallow clone (actions/checkout default) lacks older commits: unverifiable, not a made-up sha
    d = project([good])
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=a@b.c", "-c", "user.name=t", "commit", "-qm", "one"], check=True)
    first = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    r = json.load(open(f"{d}/.conventions/rules.json"))
    rule(r, "no-cross-import")["evidence"] = [{"kind": "commit", "ref": first, "date": TODAY}]
    json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=a@b.c", "-c", "user.name=t", "commit", "-qm", "two"], check=True)
    shallow = tempfile.mkdtemp(); os.rmdir(shallow)
    subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + d, shallow], check=True)
    code, out = prove(shallow); assert code == 0, out

HANG = 'import os, sys, time\nif any("import other" in open(os.path.join(d, f)).read() for d, _, fs in os.walk("src") for f in fs): time.sleep(30)\n'
d = project([good]); open(f"{d}/check.py", "w").write(HANG)
r = json.load(open(f"{d}/.conventions/rules.json")); r["timeout"] = 2
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
t0 = datetime.datetime.now(); code, out = prove(d)
assert code == 1 and "ran past 2s" in out and "not a caught violation" in out, out
assert (datetime.datetime.now() - t0).total_seconds() < 20, "prove waited on the hung check"
d = project([good]); open(f"{d}/check.py", "w").write("import time; time.sleep(30)\n")
r = json.load(open(f"{d}/.conventions/rules.json")); r["timeout"] = 1; r["check"] = "python3 check.py"  # a shell string: its child must die too
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
t0 = datetime.datetime.now(); code, out = prove(d)
assert code == 1 and "ran past 1s" in out and "clean tree: FAIL" in out, out
assert (datetime.datetime.now() - t0).total_seconds() < 15, "a shell child kept the pipe open"

# layered units: each layer named in units.layers needs its own layer-<name> rule
d = project([good])
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"layers": ["domain", "application"]}
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "no layer-domain rule" in out and "no layer-application rule" in out, out
r["rules"] += [{"id": "layer-domain", "open": "QUESTIONS.md Q4",
                "legal": [{"path": "src/a/domain/x.txt", "content": "ok\n"}]},
               {"id": "layer-application", "notApplicable": "thin, ADR-0002"}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
# a template with layer folders and no units.layers: declare them, or say [] when they are not layers
d = project([good])
os.makedirs(f"{d}/.conventions/templates/m/domain"); os.makedirs(f"{d}/.conventions/templates/m/adapters")
open(f"{d}/.conventions/templates/m/a.txt", "w").write("x\n")
open(f"{d}/.conventions/templates/m.md", "w").write("Placeholder sample-item.\n")
r = json.load(open(f"{d}/.conventions/rules.json"))
r["templates"] = [{"name": "m", "dir": ".conventions/templates/m", "placeholder": "sample-item",
                   "sample": "src/sample", "from": {"source": "fixture", "checked": TODAY}}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "layer folders adapters, domain but units.layers is unset" in out, out
r["units"] = {"layers": []}; json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out

# a template records where it came from: a real unit, a source, or a proposal with its question
def with_template(**t):
    d = project([good])
    os.makedirs(f"{d}/.conventions/templates/m")
    open(f"{d}/.conventions/templates/m/a.txt", "w").write("x\n")
    open(f"{d}/.conventions/templates/m.md", "w").write("Placeholder sample-item.\n")
    meta = {"name": "m", "dir": ".conventions/templates/m", "placeholder": "sample-item",
            "sample": "src/sample", "from": {"source": "https://example.test/layout", "checked": TODAY}}
    meta.update(t)
    r = json.load(open(f"{d}/.conventions/rules.json"))
    r["templates"] = [meta]
    json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
    return d

d = with_template(); code, out = prove(d); assert code == 0 and "template m: pass" in out, out
d = with_template(**{"from": None})
code, out = prove(d); assert code == 1 and 'no "from"' in out, out
d = with_template(**{"from": {"unit": "src/tag", "checked": TODAY}})
code, out = prove(d); assert code == 1 and "is not a real unit" in out, out
os.makedirs(f"{d}/src/tag"); code, out = prove(d); assert code == 0, out
d = with_template(**{"from": {"unit": "src/tag", "checked": TODAY, "commit": "zzz"}})
os.makedirs(f"{d}/src/tag"); code, out = prove(d); assert code == 1 and "not a short or full git sha" in out, out
tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
d = with_template(**{"from": {"source": "x", "checked": tomorrow}})
code, out = prove(d); assert code == 1 and "in the future" in out, out
old = (datetime.date.today() - datetime.timedelta(days=400)).isoformat()
d = with_template(**{"from": {"source": "x", "checked": old}})
code, out = prove(d); assert code == 1 and "more than 366 days old" in out, out
d = with_template(**{"from": {"source": "x"}})
code, out = prove(d); assert code == 1 and 'no "checked" date' in out, out
d = with_template(**{"from": {"proposal": "QUESTIONS.md Q4"}})
code, out = prove(d); assert code == 1 and 'needs "proposed"' in out, out
d = with_template(**{"from": {"proposal": "QUESTIONS.md Q4"}, "proposed": "QUESTIONS.md Q4"})
code, out = prove(d); assert code == 0 and "proposed, owner has not confirmed" in out, out
d = with_template(**{"from": {"unit": "src/tag", "source": "x", "checked": TODAY}})
code, out = prove(d); assert code == 1 and "give exactly one" in out, out
# a missing template folder fails instead of copying the whole project to the sample path
d = with_template(**{"dir": ".conventions/templates/nope"})
code, out = prove(d); assert code == 1 and "does not exist" in out, out

# a template needs a build path that stays after the first real unit, and a name a copy can rename
d = with_template(sample=None); code, out = prove(d); assert code == 1 and 'no "sample" path' in out, out
d = with_template(sample="src/sample-item")
code, out = prove(d); assert code == 1 and "uses the placeholder name" in out, out
d = with_template(placeholder="m")
code, out = prove(d); assert code == 1 and "too short to rename safely" in out, out

# the template's own manifest: beside it, naming every layer and the placeholder
d = with_template(); os.remove(f"{d}/.conventions/templates/m.md")
code, out = prove(d); assert code == 1 and "no .conventions/templates/m.md" in out, out
d = with_template(doc=".conventions/templates/m/TEMPLATE.md")
os.makedirs(f"{d}/.conventions/templates/m", exist_ok=True)
open(f"{d}/.conventions/templates/m/TEMPLATE.md", "w").write("sample-item\n")
code, out = prove(d); assert code == 1 and "is inside the template" in out, out
d = with_template(); open(f"{d}/.conventions/templates/m.md", "w").write("Nothing here.\n")
code, out = prove(d); assert code == 1 and "does not name the placeholder" in out, out

# a layer must hold code, and its rule's legal probe must come from inside it
d = project([good, {"id": "layer-domain", "open": "QUESTIONS.md Q4"}])
os.makedirs(f"{d}/.conventions/templates/m/domain")
open(f"{d}/.conventions/templates/m/a.txt", "w").write("x\n")
open(f"{d}/.conventions/templates/m.md", "w").write("sample-item domain/\n")
r = json.load(open(f"{d}/.conventions/rules.json")); r["units"] = {"layers": ["domain"]}
r["templates"] = [{"name": "m", "dir": ".conventions/templates/m", "placeholder": "sample-item",
                   "sample": "src/sample", "from": {"source": "fixture", "checked": TODAY}}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 1 and "domain/ is empty" in out, out
open(f"{d}/.conventions/templates/m/domain/x.txt", "w").write("x\n")
code, out = prove(d); assert code == 1 and "no legal probe inside domain/" in out, out
r = json.load(open(f"{d}/.conventions/rules.json")); rule(r, "layer-domain")["legal"] = [{"path": "src/a/domain/x.txt", "content": "ok\n"}]
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d); assert code == 0, out
# an empty template teaches nothing
d = with_template()
for f in os.listdir(f"{d}/.conventions/templates/m"):
    os.remove(os.path.join(f"{d}/.conventions/templates/m", f))
code, out = prove(d); assert code == 1 and "is empty" in out, out

# a template that does not pass the check when copied is the template's failure, not the project's
d = with_template()
open(f"{d}/.conventions/templates/m/bad.txt", "w").write("import other\n")
code, out = prove(d); assert code == 1 and "does not pass the check when copied" in out and "clean tree: pass" in out, out
assert "no-cross-import: caught" in out and "was refused" not in out, out  # the bad copy must not poison the rules

# the copy-time rename: every case form, in names and text, with nothing left
sys.path.insert(0, HERE)
import prove as P
assert P.form_map("sample-item")["pascal"] == "SampleItem"
t = tempfile.mkdtemp()
open(f"{t}/sample-item.ts", "w").write("export const sampleItem = 1; // SAMPLE_ITEM, sample_items\n")
os.makedirs(f"{t}/sample-items"); open(f"{t}/sample-items/x.txt", "w").write("sample-item\n")
left = P.rename_tree(t, "sample-item", "invoice")
assert not left, left
assert os.path.exists(f"{t}/invoice.ts") and os.path.exists(f"{t}/invoices/x.txt"), os.listdir(t)
text = open(f"{t}/invoice.ts").read()
assert "sample" not in text.lower() and "invoice" in text.lower(), text
# a target name that contains the old one is renamed, not reported as a leftover
t = tempfile.mkdtemp()
open(f"{t}/sample-item.ts", "w").write("sample-item\n")
left = P.rename_tree(t, "sample-item", "sample-item-v2")
assert not left, left
assert os.path.exists(f"{t}/sample-item-v2.ts"), os.listdir(t)

# coverage.json records template results too, and an older file without them says why
d = with_template(); code, _ = prove(d); assert code == 0
cov = json.load(open(f"{d}/.conventions/coverage.json")); assert "m" in cov["templates"], cov
cov.pop("templates"); json.dump(cov, open(f"{d}/.conventions/coverage.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "no template results" in out, out
prove(d); r = json.load(open(f"{d}/.conventions/rules.json")); r["templates"] = []
json.dump(r, open(f"{d}/.conventions/rules.json", "w"))
code, out = prove(d, "--verify"); assert code == 1 and "differs" in out, out
# --rule keeps the template results it did not examine
d = with_template(); prove(d)
code, out = prove(d, "--rule", "no-cross-import"); assert code == 0, out
assert "m" in json.load(open(f"{d}/.conventions/coverage.json"))["templates"]
# one id per rule: a duplicate makes every citation ambiguous
d = project([good, {**good, "statement": "a second rule with the same id"}])
code, out = prove(d); assert code == 1 and "duplicate rule id" in out, out

# an id another file can cite: kebab-case, no spaces or capitals
d = project([{**good, "id": "No Cross Import"}])
code, out = prove(d); assert code == 1 and "kebab-case" in out, out

# evidence may be an incident (a commit or revert that is not in this repo)
d = project([{**good, "evidence": [{"kind": "incident", "ref": "revert of #212", "date": "2026-01-15"}]}])
code, out = prove(d); assert code == 0, out
# --verify alone reads seals and runs no check; --verify --full re-runs the probes
d = project([good]); prove(d)
open(f"{d}/check.py", "w").write("import sys; sys.exit(0)\n")  # the check stops biting, the record is untouched
code, out = prove(d, "--verify"); assert code == 0 and "no check run" in out, out
code, out = prove(d, "--verify", "--full"); assert code == 1 and "differs" in out, out
# an owner's accepted ADR is evidence; an ADR without Decided-by is not
d = project([{**good, "adr": "docs/adr/0001-x.md", "evidence": [{"kind": "decision", "ref": "docs/adr/0001-x.md", "date": "2026-01-15"}]}])
os.makedirs(f"{d}/docs/adr"); open(f"{d}/docs/adr/0001-x.md", "w").write("# x\nStatus: accepted\nDecided-by: owner, 2026-01-15\nRules: no-cross-import\n")
code, out = prove(d); assert code == 0, out
open(f"{d}/docs/adr/0001-x.md", "w").write("# x\nStatus: proposed\nRules: no-cross-import\n")
code, out = prove(d); assert code == 1 and "not an accepted ADR" in out, out
# a compiler-held rule passes when its failure names the probe file, without the rule id
COMPILER = "import os, sys\nbad = [f for d, _, fs in os.walk('src') for f in fs if 'import other' in open(os.path.join(d, f)).read() and 'public' not in f]\nfor b in bad: print('use of internal package not allowed:', b)\nsys.exit(1 if bad else 0)\n"
d = project([{**good, "enforcer": {"tool": "go build", "names": "file"}}])
open(f"{d}/check.py", "w").write(COMPILER)
code, out = prove(d); assert code == 0, out
d = project([good]); open(f"{d}/check.py", "w").write(COMPILER)
code, out = prove(d); assert code == 1 and "does not name both" in out, out
print("ok")
