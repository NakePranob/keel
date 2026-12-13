#!/usr/bin/env python3
"""Prove a project's checks bite. Knows no language and no tool.

Reads .conventions/rules.json (version 2):

  {"version": 2,
   "check": ["make", "check"],            # the project's own check command
   "rules": [
     {"id": "no-cross-module-import", "status": "enforced",
      "adr": "docs/adr/0002-layout.md",   # accepted, with the owner's Decided-by: line
      "statement": "...",
      "enforcer": {"tool": "...", "at": "...", "ref": "..."},
      "violation": [{"path": "services/a/x.go", "content": "..."}],   # each must fail
      "legal":     [{"path": "services/a/y.go", "content": "..."}]},  # each must pass
       # an entry may be a list: those files are written together (a cycle needs both)
     {"id": "...", "status": "candidate", "violation": [...], "legal": [...]},  # proven, not yet the owner's
     {"id": "...", "status": "candidate", "proposed": "QUESTIONS.md Q3"},       # undecided, no probes yet
     {"id": "...", "status": "off", "off": {"reason": "why, ADR-0005", "revisit": "2027-03-31"}}],
   "templates": [{"name": "module", "dir": ".conventions/templates/module",
                  "placeholder": "sample-item", "sample": "internal/module",
                  "from": {"unit": "internal/tag", "checked": "2026-11-30"}}]}
     # prove copies each template to its sample path, renames the placeholder to
     # that path's name, and the clean run must pass with it placed: a template
     # that does not survive a copy fails here. from records where the template
     # came from; a template also needs <dir>.md naming every layer.

For each rule, in a scratch copy of the project (heavy dependency folders are
linked, not copied, except node_modules in a Next project, which Turbopack
will not follow out of the project): the clean tree passes; each
violation file, written alone, makes the check exit non-zero with output
naming the rule id and the file; each legal file, written alone, passes.
An enforced rule with no violation fails. An enforced rule's adr is accepted
by the owner (a Decided-by: line): an agent's own choice stays a candidate,
whose exam is proven but never sealed. An off rule is listed with its reason
and never run. A rule with its own "check" must name the file that "runs" it
on real input (a hook, a CI step); a "proposed" rule is marked unconfirmed.
Results go to .conventions/coverage.json (--rule updates only that rule).
coverage.json is sealed to each enforced rule's exam (its text, the check, the
enforcer config, the probes, the exceptions), so editing one of those fails
--verify until a fresh prove run re-seals it, and the edit shows in the same diff.
--verify alone compares the seals (seconds, every push); --verify --full re-runs
every probe (nightly, after a tool upgrade).

Every check run is killed after "timeout" seconds (default 900); a hung probe
is a failure, never a catch.

It also fails, outside coverage.json, on a record that is wrong: a rules.json
that is not version 2; a status that is not enforced, candidate or off; an off
rule with no reason or with probes; an enforced rule whose adr is missing or not
accepted by the owner, or that is still proposed; an exception with no reason, or
no "expires" (YYYY-MM-DD, at most 366 days ahead) and no "permanent" ADR that
names its path, or whose path matches nothing; a layer-<name> rule with no legal
probe inside that layer; a template folder that is missing or empty, a bad
"from"; a units.at, units.shared,
units.wiring or enforcer.at that matches nothing, or an enforcer.at that no
longer contains enforcer.ref; a covers or units.exempt entry that names no unit;
an ADR whose "Rules:" line names a rule that is absent or points at another ADR;
two ADRs with the same number; an ADR a rule rests on with no "Decided-by:"
line; and hidden characters (zero-width, bidi, tag) in the files agents read as
instructions.

What would only make the record better is printed as NOTE by a proving run, and
never fails or shows in --verify: a unit no rule touches, a missing structure or
layer rule, a template with no "from", "sample" or <dir>.md, a rule its ADR does
not list. An ADR no rule cites, with neither line, predates keel and is left alone.

A date that passes never turns CI red: an off or candidate rule past its
"revisit", an exception past "expires" and a template not compared with its
source for a year are printed as WARN, and audit lists them.

  prove.py [--root DIR] [--rule ID] [--verify]
"""
import argparse, datetime, glob, hashlib, json, os, re, shutil, signal, subprocess, sys, tempfile

HEAVY = {"node_modules", "vendor", ".venv", "venv", "target", "build", ".gradle", ".next", "Pods"}


def hoisted(root):
    """The node_modules of the workspace this project is a half of, when there is one."""
    d = os.path.realpath(root)
    while os.path.exists(os.path.join(d, "package.json")) or d == os.path.realpath(root):
        if os.path.exists(os.path.join(d, ".git")) or os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)
        if os.path.isdir(os.path.join(d, "node_modules")):
            return os.path.join(d, "node_modules")
    return None


def discard(base):
    """Remove a scratch copy, with the workspace level above it when scratch made one."""
    up = os.path.dirname(base)
    shutil.rmtree(up if os.path.basename(up).startswith("prove-") else base, ignore_errors=True)


def scratch(root):
    dst = tempfile.mkdtemp(prefix="prove-")
    tmp = os.path.realpath(os.path.dirname(dst))  # a TMPDIR inside the project is never copied into itself

    def skip(d, names):
        return [n for n in names if n in HEAVY or os.path.realpath(os.path.join(d, n)) == tmp]

    # Next 16 Turbopack refuses a node_modules symlink that points outside the project: copy it there
    copy_deps = bool(glob.glob(os.path.join(root, "next.config.*")))
    above = hoisted(root)
    if above:  # a workspace keeps some of this half's packages at its root: keep them one level up here too
        os.symlink(above, os.path.join(dst, "node_modules"))
        dst = os.path.join(dst, "half")
        os.mkdir(dst)
    for name in os.listdir(root):
        src, out = os.path.join(root, name), os.path.join(dst, name)
        if name == ".git" or os.path.realpath(src) == tmp:
            continue
        if name == "node_modules" and copy_deps and os.path.isdir(src):
            shutil.copytree(src, out, symlinks=True)
            for d, dirs, fs in os.walk(src):  # a workspace's packages sit above this half: a relative link there breaks in the copy
                for n in dirs + fs:
                    p = os.path.join(d, n)
                    if os.path.islink(p) and not os.path.realpath(p).startswith(os.path.realpath(root) + os.sep):
                        q = os.path.join(out, os.path.relpath(p, src))
                        os.remove(q)
                        os.symlink(os.path.realpath(p), q)
        elif name in HEAVY:  # ponytail: shared, not copied; probes never write there
            os.symlink(src, out)
        elif os.path.isdir(src):  # nested node_modules etc. are linked too, not copied
            shutil.copytree(src, out, symlinks=True, ignore=skip)
            for d, dirs, _ in os.walk(src):
                for n in [n for n in dirs if n in HEAVY]:
                    os.symlink(os.path.join(d, n), os.path.join(out, os.path.relpath(d, src), n))
                dirs[:] = [n for n in dirs if n not in HEAVY]
        else:
            shutil.copy2(src, out)
    return dst


TIMEOUT = 900  # seconds per check run; rules.json "timeout" overrides it


def run(cmd, cwd, timeout=TIMEOUT):
    """Run the check; one that hangs is killed with its children and reported, never waited on."""
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         shell=isinstance(cmd, str), start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        return p.returncode, out
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)  # a shell string or a test runner leaves children holding the pipe
        except ProcessLookupError:
            pass
        p.communicate()
        return 124, f"TIMEOUT: the check ran past {timeout}s and was killed (rules.json \"timeout\")"


def case_clash(base, rel):
    """On a case-insensitive disk (macOS default), Dto/ lands inside dto/: name it instead of a false result."""
    d = base
    for part in rel.split("/"):
        names = os.listdir(d) if os.path.isdir(d) else []
        clash = [n for n in names if n.lower() == part.lower() and n != part]
        if clash and os.path.exists(os.path.join(d, part)):  # only a disk that ignores case finds the other name
            return f"{rel}: '{part}' and existing '{clash[0]}' differ only by case; this disk ignores case, run on a case-sensitive one (Linux CI)"
        d = os.path.join(d, part)
    return None


def with_files(base, probes, cmd, timeout=TIMEOUT):
    """Write every probe in the group, run the check once, then put the tree back.

    A cycle needs two files at once; writing them alone would prove nothing.
    """
    saved = []  # (path, existed, old bytes, folders this group created)
    try:
        for probe in probes:
            clash = case_clash(base, probe["path"])
            if clash:
                return 0, "CASE: " + clash
            path = os.path.join(base, probe["path"])
            existed = os.path.exists(path)
            old = open(path, "rb").read() if existed else None
            made, d = [], os.path.dirname(path)
            while not os.path.exists(d):
                made.append(d); d = os.path.dirname(d)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(probe["content"])
            saved.append((path, existed, old, made))
        return run(cmd, base, timeout)
    finally:
        for path, existed, old, made in reversed(saved):
            if existed:
                open(path, "wb").write(old)
            else:
                if os.path.exists(path):
                    os.remove(path)
                for d in made:  # deepest first; an empty folder left behind trips later probes
                    if os.path.isdir(d) and not os.listdir(d):
                        os.rmdir(d)


MAX_DAYS = 366  # the furthest an exception may expire or a rule be revisited; past that, "permanent" in an ADR
STATUSES = ("enforced", "candidate", "off")
V1_KEYS = ("notApplicable", "deferred", "proseOnly", "retired", "retiredOn", "replacedBy", "open", "evidence")
WARN = "WARN: "  # a hygiene line that reports, never fails: a date passing is not a code change
UNPROVEN = "not proven: no \"sample\" path to copy it to"
NOTE = "NOTE: "  # what would make the record better; never fails, and --verify (every push) leaves it out


def st(r):
    return r.get("status")


def accepted(root, adr):
    """The ADR exists and the owner accepted it: the gate between candidate and enforced."""
    p = os.path.join(root, str(adr or ""))
    if not adr or not os.path.isfile(p):
        return False
    text = open(p, encoding="utf-8", errors="ignore").read()
    return bool(re.search(r"Status:\s*accepted", text, re.I) and re.search(r"Decided-by:\s*\S", text))
LAYER_NAMES = {"domain", "application", "usecases", "use-cases", "use_cases", "ports",
               "adapters", "adapter", "infrastructure", "infra"}
HIDDEN = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
READ = {"AGENTS.md", "CLAUDE.md", "GLOSSARY.md", "CONTEXT.md", "QUESTIONS.md"}
READ_DIRS = (".conventions", "docs/adr", ".claude", ".cursor", ".github")


def form_map(name):
    """The case forms build-unit renames: Tag, tag, tags, TAG, tag_item, tag-item, tagItem, TagItem."""
    words = [w for w in re.split(r"[-_\s]+", str(name)) if w]
    if not words:
        return {}
    low = [w.lower() for w in words]

    def plural(w):
        if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
            return w[:-1] + "ies"
        if w.endswith(("s", "x", "z", "ch", "sh")):
            return w + "es"
        return w + "s"

    def pascal(ws):
        return "".join(w[:1].upper() + w[1:] for w in ws)

    plow = low[:-1] + [plural(low[-1])]
    p, pp = pascal(low), pascal(plow)
    return {
        "kebab": "-".join(low), "snake": "_".join(low), "joined": "".join(low),
        "upper": "".join(low).upper(), "usnake": "_".join(low).upper(), "ukebab": "-".join(low).upper(),
        "pascal": p, "camel": p[:1].lower() + p[1:],
        "pkebab": "-".join(plow), "psnake": "_".join(plow), "pjoined": "".join(plow),
        "pupper": "".join(plow).upper(), "pusnake": "_".join(plow).upper(), "pukebab": "-".join(plow).upper(),
        "ppascal": pp, "pcamel": pp[:1].lower() + pp[1:],
    }


def rename_tree(dst, old, new):
    """Rename every case form of old to new in file names and text; return what is left.

    This is the copy step build-unit does by hand. A template that keeps its
    placeholder in a path or a file is copied with it, so prove fails it here.
    """
    if len(str(old)) < 3:
        return ["placeholder too short to rename safely"]
    om, nm = form_map(old), form_map(new)
    pairs = {}
    for k, a in om.items():
        b = nm.get(k)
        if a and b and a != b:
            pairs[a] = b
    ordered = sorted(pairs.items(), key=lambda kv: len(kv[0]), reverse=True)

    def sub(s):
        for a, b in ordered:
            s = s.replace(a, b)
        return s

    for d, dirs, fs in os.walk(dst, topdown=False):
        dirs[:] = [n for n in dirs if n not in HEAVY and n != ".git"]
        for f in fs:
            p = os.path.join(d, f)
            try:
                text = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            text2 = sub(text)
            if text2 != text:
                open(p, "w", encoding="utf-8").write(text2)
        for n in dirs + fs:
            p = os.path.join(d, n)
            n2 = sub(n)
            if n2 != n and not os.path.exists(os.path.join(d, n2)):
                os.rename(p, os.path.join(d, n2))
    forms = sorted({a for a in om.values() if a and not any(a != b and a in b for b in nm.values())},
                   key=len, reverse=True)
    left = []
    for d, dirs, fs in os.walk(dst):
        dirs[:] = [n for n in dirs if n not in HEAVY and n != ".git"]
        for n in dirs + fs:
            if any(a in n for a in forms):
                left.append(os.path.relpath(os.path.join(d, n), dst))
        for f in fs:
            p = os.path.join(d, f)
            try:
                text = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            if any(a in text for a in forms):
                left.append(os.path.relpath(p, dst))
    return left


def place_templates(base, rules, only=None):
    """Copy each template to its sample path and rename its placeholder there.

    Returns the folders it created and, per template, the paths it placed and
    the problems that make the copy unlike a real unit.
    """
    created, info = [], {}
    for t in rules.get("templates", []):
        name = t.get("name") or t.get("dir")
        if only and name != only:
            continue
        info[name] = {"paths": [], "errors": []}
        d = os.path.join(base, t.get("dir", ""))
        if not t.get("dir") or not os.path.isdir(d):
            info[name]["errors"].append(f"dir {t.get('dir') or '(none)'} does not exist: nothing to copy")
            continue
        samples = t.get("sample")
        if not samples:
            info[name]["unproven"] = True
            continue
        entries = samples if isinstance(samples, list) else [samples]
        for sp in entries:
            if isinstance(sp, dict):
                src = os.path.join(base, t.get("dir", ""), sp.get("from", ""))
                to = sp.get("to")
            else:
                src, to = os.path.join(base, t.get("dir", "")), sp
            if not to:
                info[name]["errors"].append("a sample entry has no \"to\" path")
                continue
            dst = os.path.join(base, to)
            if os.path.exists(dst):
                info[name]["paths"].append(to)
                continue
            if not os.path.exists(src):
                info[name]["errors"].append(f"sample source {os.path.relpath(src, base)} does not exist")
                continue
            shutil.copytree(src, dst)
            created.append(dst)
            ph = t.get("placeholder") or os.path.basename(str(t.get("dir", "")).rstrip("/"))
            target = os.path.basename(str(to).rstrip("/"))
            if len(str(ph)) < 3:
                info[name]["errors"].append(f"placeholder {ph!r} is too short to rename safely")
            elif target and target not in form_map(ph).values():  # samples/ beside sample/ is the same name, not a new one
                left = rename_tree(dst, ph, target)
                if left:
                    info[name]["errors"].append(
                        f"placeholder {ph!r} remains after renaming to {target!r}: {', '.join(left[:3])}")
            info[name]["paths"].append(to)
    return created, info


def place_run(base, rules, name, cmd, timeout):
    """Copy one template, run the check with only it placed, and remove it again."""
    created, _ = place_templates(base, rules, only=name)
    try:
        return run(cmd, base, timeout)
    finally:
        for p in created:
            shutil.rmtree(p, ignore_errors=True)


def hygiene(root, rules, today=None):
    """Problems that hold the rules themselves honest; they never go into coverage.json."""
    today = today or datetime.date.today().isoformat()
    horizon = (datetime.date.fromisoformat(today) + datetime.timedelta(days=MAX_DAYS)).isoformat()
    out = []

    def date(v):
        try:
            return datetime.date.fromisoformat(str(v)).isoformat()
        except ValueError:
            return None

    ids = {r["id"] for r in rules.get("rules", []) if isinstance(r.get("id"), str)}
    seen_ids = set()
    for r in rules.get("rules", []):
        rid = r.get("id")
        if not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9]+(?:[-_./][A-Za-z0-9]+)*", rid):
            out.append(f"rule id {rid!r}: use kebab-case, or the tool's own rule name (fsd/public-api, TestOutside); every rule needs an id another file can cite")
            continue
        if rid in seen_ids:
            out.append(f"{rid}: duplicate rule id: two rules share one id, so a failure, an ADR or a review cannot say which rule it means")
            continue
        seen_ids.add(rid)
        old = [k for k in V1_KEYS if k in r]
        if old:
            out.append(f"{rid}: {', '.join(old)} is version 1: see the mapping in govern/references/rules-format.md")
        status = st(r)
        if status not in STATUSES:
            out.append(f"{rid}: status {status!r} is not one of enforced, candidate, off")
            continue
        has_probes = bool(r.get("violation") or r.get("legal"))
        if status == "off":
            off = r.get("off") if isinstance(r.get("off"), dict) else {}
            if not off.get("reason"):
                out.append(f"{rid}: off with no \"off\": {{\"reason\": ...}}: say why it does not apply, or why it waits, and the ADR")
            if has_probes:  # prove skips them, so a passing rule hides here
                out.append(f"{rid}: off but has probes, which prove.py never runs: enforce it, or drop the probes")
        elif r.get("off"):
            out.append(f"{rid}: {status} but carries \"off\": drop one")
        if status == "enforced":
            if not r.get("adr"):
                out.append(f"{rid}: enforced with no \"adr\": the owner's accepted decision is what makes a rule enforced; "
                           "keep it candidate until the owner accepts one")
            elif os.path.isfile(os.path.join(root, r["adr"])) and not accepted(root, r["adr"]):
                out.append(f"{rid}: enforced, but {r['adr']} is not accepted (Status: accepted and the owner's Decided-by: line): "
                           "keep it candidate until the owner accepts it")
            if r.get("proposed"):
                out.append(f"{rid}: enforced and proposed at once: the owner has not answered, so keep it candidate")
        revisit = (r.get("off") or {}).get("revisit") if isinstance(r.get("off"), dict) else r.get("revisit")
        if revisit is not None:
            due = date(revisit)
            if not due:
                out.append(f"{rid}: revisit {revisit} is not a YYYY-MM-DD date")
            elif due > horizon:
                out.append(f"{rid}: revisit {due} is more than {MAX_DAYS} days away: pick a nearer date")
            elif due < today:
                out.append(f"{WARN}{rid}: {status}, revisit {due} has passed: enforce it, turn it off, or set a new date")
        ref = (r.get("enforcer") or {}).get("ref")
        at = (r.get("enforcer") or {}).get("at")
        if ref and at:
            texts = [open(x, encoding="utf-8", errors="ignore").read() for x in glob.glob(os.path.join(root, at)) if os.path.isfile(x)]
            if texts and not any(str(ref) in t for t in texts):
                out.append(f"{rid}: enforcer.at {at} no longer contains {ref!r}: the tool rule was removed or renamed")
        for e in r.get("exceptions", []):
            exp = date(e.get("expires"))
            if not e.get("reason"):
                out.append(f"{r['id']}: exception {e.get('path')} has no reason: name the ADR that keeps it")
            if e.get("permanent"):
                if e.get("expires"):
                    out.append(f"{r['id']}: exception {e.get('path')} is both permanent and expires: pick one")
                elif not os.path.isfile(os.path.join(root, str(e["permanent"]))):
                    out.append(f"{r['id']}: exception {e.get('path')} is permanent by {e['permanent']}, which does not exist: "
                               "a forever exception needs the ADR file that decides it")
                elif e.get("path") and not re.search(  # the whole path: src/a must not pass on src/abc
                        r"(?<![\w./-])" + re.escape(e["path"].rstrip("/")) + r"(?![\w.-])",
                        open(os.path.join(root, str(e["permanent"])), encoding="utf-8", errors="ignore").read()):
                    out.append(f"{r['id']}: exception {e['path']} is permanent by {e['permanent']}, but that ADR does not "
                               "name the path: the ADR that keeps code forever says which code")
            elif not e.get("expires"):
                out.append(f"{r['id']}: exception {e.get('path')} has no \"expires\" date: add one within {MAX_DAYS} days, "
                           "or \"permanent\": the ADR path that keeps it forever")
            elif not exp:
                out.append(f"{r['id']}: exception {e.get('path')} expires {e['expires']}, which is not a YYYY-MM-DD date")
            elif exp < today:
                out.append(f"{WARN}{r['id']}: exception {e.get('path')} expired {e['expires']}: fix the code or renew it in a new ADR")
            elif exp > horizon:
                out.append(f"{r['id']}: exception {e.get('path')} expires {exp}, more than {MAX_DAYS} days away: "
                           "pick a nearer date, or make it \"permanent\" with the ADR that says so")
            if e.get("path") and not glob.glob(os.path.join(root, e["path"])):
                out.append(f"{r['id']}: exception {e['path']} matches nothing: the code was fixed or moved; delete the exception")
        at = (r.get("enforcer") or {}).get("at")
        if at and not glob.glob(os.path.join(root, at)):  # a glob is a valid at; sealed() reads every match
            out.append(f"{r['id']}: enforcer config {at} does not exist: the check cannot be reading it")
    units = rules.get("units") or {}
    templates = rules.get("templates", [])
    at_matches = glob.glob(os.path.join(root, re.sub(r"\{[^}]*\}", "*", units["at"]))) if units.get("at") else []
    # no real unit yet: a template's sample stands in for the first one
    greenfield = bool(templates) and not at_matches and any(t.get("sample") for t in templates)
    if units.get("at") and not greenfield and not at_matches:
        out.append(f"units.at {units['at']} matches no folder: units were moved or renamed, and rules that read it check nothing")
    if units.get("at") and not greenfield and at_matches:  # a unit no rule touches drifts unchecked
        at_matches = [p.rstrip("/\\") for p in at_matches]  # src/a/ and src/a are the same unit
        named = {}
        for p in at_matches:
            if os.path.isdir(p):
                named.setdefault(os.path.basename(p), []).append(p)
        for name, ps in named.items():
            if len(ps) > 1:  # covers matches by name, so two units with one name cannot be told apart
                out.append(NOTE + f"units.at matches {len(ps)} units named {name} "
                           f"({', '.join(sorted(os.path.relpath(x, root) for x in ps))}): "
                           "rename one unit or narrow units.at, since covers matches a unit by name")
        unit_dirs = {name: ps[0] for name, ps in named.items() if len(ps) == 1}
        exempt = {}
        for e in units.get("exempt") or []:
            name = e.get("unit") if isinstance(e, dict) else None
            reason = e.get("reason") if isinstance(e, dict) else None
            if not name or not reason:
                out.append("units.exempt needs an object with \"unit\" and \"reason\": a skip nobody can check")
            elif name not in unit_dirs:
                out.append(f"units.exempt names {name}, which is not a unit: delete it or fix the name")
            else:
                exempt[name] = reason
        covered, unknown = set(), {}
        for r in rules.get("rules", []):
            if st(r) != "enforced":
                continue  # a rule nothing enforces cannot cover a unit
            covers = r.get("covers") or []
            if isinstance(covers, str):
                covers = [covers]
            for name in covers:
                if name == "*":
                    covered |= set(unit_dirs)
                elif name in unit_dirs:
                    covered.add(name)
                else:
                    unknown.setdefault(r["id"], []).append(name)
            paths = []
            for key in ("violation", "legal"):
                for group in r.get(key) or []:
                    for p in (group if isinstance(group, list) else [group]):
                        if isinstance(p, dict) and p.get("path"):
                            paths.append(str(p["path"]))
            at = (r.get("enforcer") or {}).get("at")
            if at:
                paths.append(str(at))
            for name, d in unit_dirs.items():
                prefix = os.path.relpath(d, root).replace(os.sep, "/")
                if any(p == prefix or p.startswith(prefix + "/") for p in paths):
                    covered.add(name)
        for rid, names in unknown.items():
            out.append(f"{rid}: covers {', '.join(names)}, which is not a unit: fix the name or drop it")
        bare = [name for name in sorted(unit_dirs) if name not in covered and name not in exempt]
        if bare:  # one line, however many units
            out.append(NOTE + f"no rule touches {len(bare)} unit(s): {', '.join(bare[:8])}{', ...' if len(bare) > 8 else ''}: "
                       "if a rule applies in every unit, give it \"covers\": [\"*\"]; else add a probe inside, or a reason in units.exempt")
    for p in units.get("shared", []) + units.get("wiring", []):
        if not os.path.exists(os.path.join(root, p)):
            out.append(f"units: {p} does not exist: moved or renamed, and rules that name it check nothing")
    adr_dir, seen = os.path.join(root, "docs/adr"), {}
    adrs = {}
    # A half's rules name the repo's ADR log as ../docs/adr/…: read the log they name, not only root's own.
    adr_dirs = {os.path.normpath(adr_dir)} | {
        os.path.normpath(os.path.join(root, os.path.dirname(r["adr"]))) for r in rules.get("rules", []) if r.get("adr")}
    for d in sorted(x for x in adr_dirs if os.path.isdir(x)):
        shown, seen = os.path.relpath(d, root).replace(os.sep, "/"), {}
        for f in sorted(os.listdir(d)):
            m = re.match(r"(\d+)-", f)
            if m and int(m.group(1)) in seen:  # two branches each took the next number
                out.append(f"{shown}/{f}: number {m.group(1)} is also used by {seen[int(m.group(1))]}: renumber one")
            elif m:
                seen[int(m.group(1))] = f
            if f.endswith(".md") and d == os.path.normpath(adr_dir):
                adrs[f"docs/adr/{f}"] = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
            elif f.endswith(".md") and not os.path.realpath(d).startswith(os.path.realpath(root) + os.sep):
                text = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
                h = HIDDEN.search(text, 1 if text.startswith("\ufeff") else 0)  # the walk below covers the log inside root
                if h:
                    out.append(f"{shown}/{f}:{text.count(chr(10), 0, h.start()) + 1}: hidden character U+{ord(h.group()):04X}; agents read it, people do not see it")

    def rules_line(text):
        """The ADR's `Rules:` line: the ids it decides, or 'none' for a domain decision no check holds."""
        m = re.search(r"^Rules:\s*(.*)$", text, re.M | re.I)
        return None if m is None else [x.strip() for x in m.group(1).split(",") if x.strip()]

    adr_of = {r["id"]: r.get("adr") for r in rules.get("rules", [])}
    halves = set()  # (rule id, the ADR file it cites) in each record below this one
    for pat in ("*", "*/*"):
        for f in glob.glob(os.path.join(root, pat, ".conventions/rules.json")):
            half = os.path.dirname(os.path.dirname(f))
            try:
                halves |= {(r["id"], os.path.realpath(os.path.join(half, r["adr"])))
                           for r in json.load(open(f, encoding="utf-8")).get("rules", []) if r.get("adr")}
            except (ValueError, KeyError, AttributeError):
                pass  # that half's own run says what is wrong with it
    for r in rules.get("rules", []):  # a rule that cites a decision nothing records
        if r.get("adr") and not os.path.isfile(os.path.join(root, r["adr"])):
            out.append(f"{r['id']}: adr {r['adr']} does not exist: the rule cites a decision nothing records")
    for path, text in adrs.items():
        is_accepted = re.search(r"Status:\s*accepted", text, re.I)
        listed = rules_line(text)
        if listed is None and path not in adr_of.values() and not re.search(r"Decided-by:\s*\S", text):
            continue  # a decision from before the record, which no rule rests on: not this file's business
        if is_accepted and not re.search(r"Decided-by:\s*\S", text):
            out.append(f"{path}: Status accepted but no 'Decided-by:' line: only the owner accepts a decision")
        if is_accepted and listed is None:  # an accepted decision that no rule entry holds
            out.append(NOTE + f"{path}: Status accepted but no 'Rules:' line: name the rule ids it decides, or 'Rules: none' with the reason")
        if not is_accepted and not re.search(r"Status:\s*proposed", text, re.I):
            continue  # superseded or rejected: its ids may be gone, which is how a rule is retired
        for rid in listed or []:
            if rid.lower() == "none":
                continue
            if (rid, os.path.realpath(os.path.join(root, path))) in halves:
                continue  # a half of a monorepo holds it, in its own record, citing this ADR
            if rid not in ids:
                out.append(f"{path}: Rules names {rid}, which is not in .conventions/rules.json: the decision has no entry")
            elif adr_of.get(rid) != path:
                out.append(f"{path}: Rules names {rid}, but that rule's adr is {adr_of.get(rid) or 'unset'}: point them at each other")
    for rid, adr in adr_of.items():  # the other direction: an ADR that does not name its rule
        if not adr or adr not in adrs:
            continue
        if rid not in (rules_line(adrs[adr]) or []):
            out.append(NOTE + f"{rid}: adr {adr} does not list it in 'Rules:': the rule is not traceable to its decision")

    for rid in ("known-places", "unit-shape", "no-cycles"):  # present unless the owner turns it off
        if rid not in ids:
            out.append(NOTE + f"rules.json has no {rid} rule: add it, or add it with status off and the ADR that says why")
    if (rules.get("units") or {}).get("shared") and "shared-no-unit-import" not in ids:
        out.append(NOTE + "rules.json has no shared-no-unit-import rule although units.shared is set: shared code must not import a unit")
    layers = units.get("layers")
    if "{layer}" in str(units.get("at")):  # Feature-Sliced Design: units sit in layers, so a unit holds no layer folder
        layers = []
    if layers:  # layered or hexagonal: one import rule per layer, or the folders are only names
        for name in layers:
            if f"layer-{name}" not in ids:
                out.append(NOTE + f"units.layers names {name}, but rules.json has no layer-{name} rule: say what {name} may "
                           "import (the layers inside it and shared code) with probes, or add it with status off and the ADR")
            else:
                rule = next(r for r in rules.get("rules", []) if r["id"] == f"layer-{name}")
                probes = [p for group in rule.get("legal") or [] for p in (group if isinstance(group, list) else [group])]
                if (st(rule) == "enforced" or rule.get("legal")) and st(rule) != "off" and not any(
                        f"/{name.lower()}/" in "/" + str(p.get("path", "")).lstrip("/").lower() for p in probes):
                    out.append(f"layer-{name}: no legal probe inside {name}/: the template's own file is the example "
                               "that keeps this edge honest; a probe written elsewhere proves nothing about the layer")
    elif layers is None:
        for t in templates:
            for d, dirs, _ in os.walk(os.path.join(root, t.get("dir", ""))):
                found = sorted(n for n in dirs if n.lower() in LAYER_NAMES)
                if len(found) >= 2:
                    out.append(NOTE + f"template {t.get('name')} has layer folders {', '.join(found)} but units.layers is unset: "
                               "list them inner first so each gets an import rule, or set \"layers\": [] if they are not layers")
                    break

    seen_names = set()
    for t in templates:
        name = t.get("name") or t.get("dir") or "?"
        if name in seen_names:
            out.append(f"template {name}: two templates share this name: build-unit cannot tell which one to copy")
        seen_names.add(name)
        d = os.path.join(root, str(t.get("dir", "")))
        if not t.get("dir"):
            out.append(f"template {name}: no \"dir\": build-unit has nothing to copy")
        elif not os.path.isdir(d):
            out.append(f"template {name}: dir {t['dir']} does not exist: build-unit would copy nothing")
        elif not any(fs for _, _, fs in os.walk(d)):
            out.append(f"template {name}: {t['dir']} is empty: a template with no file teaches nothing")
        ph = t.get("placeholder") or os.path.basename(str(t.get("dir", "")).rstrip("/"))
        if ph and len(str(ph)) < 3:
            out.append(f"template {name}: placeholder {ph!r} is too short to rename safely: pick a name of three characters or more")
        src = t.get("from")
        if not isinstance(src, dict) or not src:
            out.append(NOTE + f"template {name}: no \"from\": record the real unit it was copied from (unit + checked), "
                       "the source (source + checked), or the proposal (proposal + \"proposed\")")
        else:
            kinds = [k for k in ("unit", "source", "proposal") if src.get(k)]
            if len(kinds) != 1:
                out.append(f"template {name}: from names {', '.join(kinds) or 'nothing'}: give exactly one of unit, source or proposal")
            else:
                if kinds[0] == "unit":
                    unit = str(src["unit"])
                    if "{" in unit or not os.path.exists(os.path.join(root, unit)):
                        out.append(f"template {name}: from.unit {unit} is not a real unit: a template copied from nothing has no source to compare against")
                    if src.get("commit") and not re.fullmatch(r"[0-9a-f]{7,40}", str(src["commit"])):
                        out.append(f"template {name}: from.commit {src['commit']} is not a short or full git sha")
                if kinds[0] != "proposal":
                    chk = date(src.get("checked"))
                    if not src.get("checked"):
                        out.append(f"template {name}: from has no \"checked\" date: say when it was last compared with its source")
                    elif not chk:
                        out.append(f"template {name}: from.checked {src['checked']} is not a YYYY-MM-DD date")
                    elif chk > today:
                        out.append(f"template {name}: from.checked {chk} is in the future")
                    elif chk < (datetime.date.fromisoformat(today) - datetime.timedelta(days=MAX_DAYS)).isoformat():
                        out.append(f"{WARN}template {name}: from.checked {chk} is more than {MAX_DAYS} days old: compare the template with its source again")
                if kinds[0] == "proposal" and not t.get("proposed"):
                    out.append(f"template {name}: from.proposal needs \"proposed\": the question the owner answers before units copy it")
        if not t.get("sample"):
            out.append(NOTE + f"template {name}: no \"sample\" path: prove copies the template there to build and test it; "
                       "keep it after the first real unit so the template never stops being checked")
        for sp in (t.get("sample") if isinstance(t.get("sample"), list) else [t.get("sample")]):
            if not sp:
                continue
            to = sp.get("to") if isinstance(sp, dict) else sp
            base_name = os.path.basename(str(to).rstrip("/")) if to else ""
            if base_name and base_name in set(form_map(ph).values()):
                out.append(NOTE + f"template {name}: sample {to} uses the placeholder name: name it like a real unit, "
                           "so prove checks that a copy renames cleanly")
        if not os.path.isdir(d):
            continue  # no folder: the message above is the whole story
        doc = t.get("doc") or (str(t.get("dir", "")).rstrip("/") + ".md")
        doc_path = os.path.join(root, doc)
        if os.path.abspath(doc_path).startswith(os.path.abspath(d) + os.sep):
            out.append(f"template {name}: doc {doc} is inside the template: it would be copied into every unit; put it beside")
        elif not os.path.isfile(doc_path):
            out.append(NOTE + f"template {name}: no {doc}: write what each folder holds and what it may import, "
                       "so the copy keeps the reason and not only the shape")
        else:
            text = open(doc_path, encoding="utf-8", errors="ignore").read()
            for layer in layers or []:
                if not re.search(r"(?<![\w-])" + re.escape(layer) + r"/", text, re.I):
                    out.append(NOTE + f"template {name}: {doc} does not explain {layer}/: say what it holds and what it may import")
            if ph and str(ph) not in text:
                out.append(NOTE + f"template {name}: {doc} does not name the placeholder {ph!r}: build-unit renames it, so the doc says what becomes what")
        for layer in layers or []:
            rule = next((r for r in rules.get("rules", []) if r["id"] == f"layer-{layer}"), None)
            if rule and st(rule) == "off":  # the owner decided this layer does not apply
                continue
            found = [x for x, _, _ in os.walk(d) if os.path.basename(x).lower() == layer.lower()]
            if not found:
                out.append(f"template {name}: no {layer}/ folder although units.layers names it: the layer rule has no code to hold")
            elif not any(fs for _, _, fs in os.walk(found[0])):
                out.append(f"template {name}: {layer}/ is empty: a layer with no file is a name, not a boundary")
    for d, dirs, fs in os.walk(root):
        rel = os.path.relpath(d, root).replace(os.sep, "/")
        dirs[:] = [n for n in dirs if n not in HEAVY and n != ".git"]
        inside = any(rel == x or rel.startswith(x + "/") for x in READ_DIRS)
        for f in fs:
            if f in READ or inside:
                text = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
                m = HIDDEN.search(text, 1 if text.startswith("\ufeff") else 0)  # a leading BOM is harmless
                if m:
                    line = text.count("\n", 0, m.start()) + 1
                    out.append(f"{os.path.normpath(os.path.join(rel, f))}:{line}: hidden character U+{ord(m.group()):04X}; agents read it, people do not see it")
    return out


def names(rid, paths, new, file_only=False):
    """The failure names the rule and at least one probe file, on lines a passing run does not print.

    file_only: the enforcer is the compiler or a maintained tool whose message
    cannot carry the rule id (Go's "use of internal package not allowed");
    naming the probe file is enough, so nobody wraps the compiler in a script.
    A tool that prints modules, not paths (import-linter: pkg.room.zz_probe),
    names the probe by its dotted module."""
    def named(path):
        base = os.path.basename(path)
        stem = os.path.splitext(base)[0]
        return base in new or bool(re.search(r"\." + re.escape(stem) + r"(?![\w])", new))
    hit = any(named(p["path"]) for p in paths)
    return hit if file_only else (rid in new and hit)


def fix_hint(result):
    """What to change, in the words of this failure: one line an agent can act on."""
    if 'no "runs" file' in result:
        return 'add "runs": the hook or CI step that runs this check on real input'
    if "TIMEOUT" in result or "hung check" in result:
        return "the check did not finish: fix the hang or give it a timeout it can meet"
    if "legal " in result and "was refused" in result:
        return "a legal example must pass: widen the check, or fix the example"
    if "passed the check" in result:
        return "make the check catch this violation: a probe the check ignores proves nothing"
    if "does not name" in result:
        return "print the rule id and the offending file on failure, so the check names what it caught"
    return "make the check catch the violation example and pass the legal one, or correct the rule"


def sealed(root, rules, only=None):
    """sha256 of each enforced rule's exam: its text, check, enforcer and its
    config file, probes, exceptions, the units it reads and the units it claims
    to cover. Candidate and off rules are not sealed: nothing trusts them, and
    turning a rule off drops its seal, which --verify sees.

    A rule, its probes and coverage.json edited in one PR can still pass --verify:
    this makes that edit visible in the diff, and a fresh prove run is what re-seals it.
    """
    out = {}
    check = json.dumps(rules.get("check"), sort_keys=True)
    units = json.dumps(rules.get("units"), sort_keys=True)
    for r in rules.get("rules", []):
        if only and r["id"] != only:
            continue
        if st(r) != "enforced":
            continue
        h = hashlib.sha256()
        h.update(check.encode())
        h.update(units.encode())  # narrowing units.at or adding an exemption is a rule change
        h.update(json.dumps({k: r.get(k) for k in (
            "statement", "check", "covers", "adr")},
            sort_keys=True).encode())
        enforcer = r.get("enforcer") or {}
        h.update(json.dumps({k: enforcer.get(k) for k in ("tool", "ref", "names")}, sort_keys=True).encode())
        at = enforcer.get("at")
        if at:
            paths = sorted(glob.glob(os.path.join(root, at))) or [os.path.join(root, at)]
            for p in paths:  # the config text decides what the check accepts, so hash it, not its name
                if os.path.isfile(p):
                    h.update(os.path.relpath(p, root).encode() + b"\0" + open(p, "rb").read())
                else:
                    h.update(b"<missing>")
        h.update(json.dumps([r.get("violation"), r.get("legal"), r.get("exceptions")], sort_keys=True).encode())
        out[r["id"]] = h.hexdigest()
    return out


VERSION_MSG = ("rules.json is not version 2: set \"version\": 2 and give every rule a status "
               "(see the mapping in govern/references/rules-format.md)")


def report(problems, notes=True):
    """Print hygiene lines; only those that are neither WARN nor NOTE fail the run."""
    bad = False
    for p in problems:
        if p.startswith(NOTE):
            if notes:
                print(p)
        elif p.startswith(WARN):
            print(p)
        else:
            print("FAIL: " + p)
            bad = True
    return bad


def decided(rules, only=None):
    """sha256 of each candidate and off rule's decision: its status, reason,
    revisit and proposed. Not an exam (nothing trusts it), but turning a rule
    off for a new reason, or answering its question, shows in the same diff,
    and the fast and the full --verify agree on it."""
    out = {}
    for r in rules.get("rules", []):
        if (only and r["id"] != only) or st(r) == "enforced":
            continue
        out[r["id"]] = hashlib.sha256(json.dumps(
            {k: r.get(k) for k in ("status", "off", "revisit", "proposed")}, sort_keys=True).encode()).hexdigest()
    return out


def quick_verify(root, rules, only=None):
    """--verify without --full: the record still matches what was proven, judged
    by the seals alone. No scratch copy and no check run, so it costs seconds.
    It cannot see a rule that stopped biting after a tool upgrade with no edit
    to the record; --full (nightly, or when .conventions/ changes) does."""
    manifest = os.path.join(root, ".conventions/coverage.json")
    if not os.path.exists(manifest):
        print("no .conventions/coverage.json: run prove.py once and commit the result")
        return 1
    raw = json.load(open(manifest))
    if "sealed" not in raw:
        print("coverage.json has no seals: it was written by an older prove.py; run prove.py once to re-seal")
        return 1
    if "templates" not in raw or "decided" not in raw:
        print("coverage.json has no template results or decisions: it was written by an older prove.py; run prove.py once to re-seal")
        return 1
    bad = report(hygiene(root, rules), notes=False)
    now = {**sealed(root, rules, only), **decided(rules, only)}  # an id is in one or the other, by status
    old = {**raw.get("sealed", {}), **raw.get("decided", {})}
    ids = {r["id"] for r in rules.get("rules", []) if not only or r["id"] == only}
    old_ids = {k for k in raw.get("rules", {}) if not only or k == only}
    if only:
        old = {k: v for k, v in old.items() if k == only}
    tmpl_now = sorted(t.get("name") or t.get("dir") for t in rules.get("templates", []))
    tmpl_old = sorted(raw.get("templates", {}))
    if now != old or ids != old_ids or (not only and tmpl_now != tmpl_old):
        changed = sorted(set(now) ^ set(old) | {k for k in now if old.get(k) != now[k]} | (ids ^ old_ids))
        print("coverage.json differs from the record: a rule was added, dropped, enforced or turned off, "
              "its text, check, enforcer config, probes, exceptions, units or covers changed since it was proven, "
              "or an off or candidate rule's reason, revisit or question changed"
              + (f" ({', '.join(changed)})" if changed else " (templates)")
              + "; re-prove and commit coverage.json:")
        for rid in changed:
            print(f"  python3 .conventions/prove.py --rule {rid}")
        if not changed or not only and tmpl_now != tmpl_old:
            print("  python3 .conventions/prove.py")
        bad = True
    if any(str(v).startswith("FAIL") for v in raw.get("rules", {}).values()) or raw.get("clean") not in (None, "pass"):
        print("coverage.json records a failure: run prove.py and fix it")
        bad = True
    if not bad:
        print(f"verify: {len(now)} sealed rules match the record (no check run; --full re-runs the probes)")
    return 1 if bad else 0


def prove(root, only=None):
    path = os.path.join(root, ".conventions/rules.json")
    if not os.path.exists(path):
        sys.exit(f"no {path}: run the govern skill first")
    rules = json.load(open(path))
    if rules.get("version") != 2:
        sys.exit(VERSION_MSG)
    cmd = rules.get("check")
    if not cmd:
        sys.exit("rules.json has no \"check\" command")
    timeout = rules.get("timeout", TIMEOUT)
    base = scratch(root)
    templates = rules.get("templates", [])
    created, info = place_templates(base, rules)
    try:
        code, out = run(cmd, base, timeout)
        result = {"clean": "pass" if code == 0 else "FAIL", "templates": {}, "rules": {}}
        clean_out = {json.dumps(cmd): set(out.splitlines())}  # what a passing run prints; a test reporter may echo rule ids there
        if code:
            for p in created:  # is the project itself clean, and only a template failing?
                shutil.rmtree(p, ignore_errors=True)
            code2, out2 = run(cmd, base, timeout)
            if code2:
                print(out2[-3000:])
                return result
            result["clean"] = "pass"
            clean_out = {json.dumps(cmd): set(out2.splitlines())}  # the clean run, not the one a bad template broke
            for t in templates:
                name = t.get("name") or t.get("dir")
                note = info.get(name) or {"paths": [], "errors": []}
                if note.get("unproven"):
                    result["templates"][name] = UNPROVEN
                    continue
                if note["errors"]:
                    result["templates"][name] = "FAIL: " + "; ".join(note["errors"])
                    continue
                c2, o2 = place_run(base, rules, name, cmd, timeout)
                result["templates"][name] = ("pass" if c2 == 0 else
                    f"FAIL: does not pass the check when copied to {', '.join(note['paths'])}: {o2.strip()[-500:]}")
            passing = [t for t in templates
                       if str(result["templates"].get(t.get("name") or t.get("dir"))).startswith("pass")]
            if passing:  # a failed copy would refuse every legal probe that lands near it
                place_templates(base, {**rules, "templates": passing})
        else:
            for t in templates:
                name = t.get("name") or t.get("dir")
                errs = (info.get(name) or {}).get("errors") or []
                result["templates"][name] = (UNPROVEN if (info.get(name) or {}).get("unproven")
                                             else "FAIL: " + "; ".join(errs) if errs else "pass")
        for t in templates:  # an unconfirmed template says so, like an unconfirmed rule
            name = t.get("name") or t.get("dir")
            v = result["templates"].get(name)
            if t.get("proposed") and v and v.startswith("pass"):
                result["templates"][name] = v + " (proposed, owner has not confirmed: " + str(t["proposed"]) + ")"
        for r in rules.get("rules", []):
            rid = r["id"]
            if only and rid != only:
                continue
            print(f"proving {rid} ...", file=sys.stderr, flush=True)
            if st(r) == "off":
                result["rules"][rid] = "off: " + str((r.get("off") or {}).get("reason"))  # listed, never run, never "caught"
                continue
            if st(r) == "candidate" and not r.get("violation"):
                result["rules"][rid] = "candidate: no probes yet"
                continue
            if not r.get("violation"):
                result["rules"][rid] = "FAIL: no violation example: give one, or make the rule candidate or off"
                continue
            if not r.get("legal"):
                result["rules"][rid] = "FAIL: no legal example: without one, a check that crashes on every input looks caught"
                continue
            runs = r.get("runs")
            if r.get("check") and not (runs and os.path.exists(os.path.join(base, runs))):
                result["rules"][rid] = "FAIL: has its own check, but no \"runs\" file in the tree (hook or CI step) runs it on real input"
                continue
            rcmd = r.get("check", cmd)  # a rule with its own command, e.g. a commit-msg linter run on a probe message
            key = json.dumps(rcmd)
            if key not in clean_out:
                clean_out[key] = set(run(rcmd, base, timeout)[1].splitlines())
            fails = []
            for p in r["violation"]:
                group = p if isinstance(p, list) else [p]  # a list is written together: a cycle needs both files
                label = " + ".join(x["path"] for x in group)
                code, out = with_files(base, group, rcmd, timeout)
                if out.startswith("CASE: "):
                    fails.append(out[6:])
                elif out.startswith("TIMEOUT: "):
                    fails.append(f"{label}: {out[9:]}; a hung check is not a caught violation")
                elif code == 0:
                    fails.append(f"{label} passed the check")
                elif not names(rid, group, "\n".join(l for l in out.splitlines() if l not in clean_out[key]),
                               (r.get("enforcer") or {}).get("names") == "file"):
                    fails.append(f"{label} failed, but the output does not name both '{rid}' and a probe file")
            for p in r.get("legal", []):
                group = p if isinstance(p, list) else [p]
                code, out = with_files(base, group, rcmd, timeout)
                if out.startswith("CASE: "):
                    fails.append(out[6:])
                elif code:
                    fails.append(f"legal {' + '.join(x['path'] for x in group)} was refused: {out.strip()[-300:]}")
            result["rules"][rid] = "FAIL: " + "; ".join(fails) if fails else "caught"
        for r in rules.get("rules", []):  # unconfirmed decisions say so, whatever their status
            v = result["rules"].get(r["id"])
            if r.get("proposed") and v and not v.startswith("FAIL"):
                result["rules"][r["id"]] = v + " (proposed, owner has not confirmed: " + r["proposed"] + ")"
            v = result["rules"].get(r["id"])
            if st(r) == "candidate" and v and not v.startswith("FAIL") and not v.startswith("candidate:"):
                # a candidate keeps its proven exam, but the owner has not made it a rule: not sealed
                result["rules"][r["id"]] = v + " (candidate: not enforced until the owner accepts its ADR)"
        return result
    finally:
        discard(base)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--rule")
    ap.add_argument("--verify", action="store_true",
                    help="compare the seals in coverage.json with the record, without running the check (fast; for every push)")
    ap.add_argument("--full", action="store_true",
                    help="with --verify: also re-run every probe (slow; nightly, after a tool upgrade, or when .conventions/ changes)")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    rules = json.load(open(os.path.join(root, ".conventions/rules.json")))
    if rules.get("version") != 2:
        sys.exit(VERSION_MSG)
    if a.verify and not a.full:
        sys.exit(quick_verify(root, rules, a.rule))
    res = prove(root, a.rule)
    res["sealed"] = sealed(root, rules, a.rule)
    res["decided"] = decided(rules, a.rule)
    by_id = {r["id"]: r for r in rules.get("rules", [])}
    for rid, v in res["rules"].items():
        print(f"{rid}: {v}")
        if v.startswith("FAIL"):  # a failure an agent can act on, without opening the ADR first
            r = by_id.get(rid, {})
            if r.get("statement"):
                print(f"  rule: {r['statement']}")
            if r.get("adr"):
                print(f"  decided in: {r['adr']}")
            print(f"  fix: {fix_hint(v)}; then run prove.py and commit coverage.json")
    for name, v in res.get("templates", {}).items():
        print(f"template {name}: {v}")
    print(f"clean tree: {res['clean']}")
    bad = (res["clean"] != "pass" or any(v.startswith("FAIL") for v in res["rules"].values())
           or any(v.startswith("FAIL") for v in res.get("templates", {}).values()))
    bad = report(hygiene(root, rules)) or bad
    manifest = os.path.join(root, ".conventions/coverage.json")
    if a.verify:
        raw = json.load(open(manifest)) if os.path.exists(manifest) else None
        old = raw
        if old and a.rule:  # one rule: compare its line only
            old = {"clean": old.get("clean"),
                   "templates": old.get("templates", {}),
                   "rules": {k: v for k, v in old.get("rules", {}).items() if k == a.rule},
                   "sealed": {k: v for k, v in old.get("sealed", {}).items() if k == a.rule},
                   "decided": {k: v for k, v in old.get("decided", {}).items() if k == a.rule}}
        if old is None:
            print("no .conventions/coverage.json: run prove.py once and commit the result")
            bad = True
        elif raw is not None and "sealed" not in raw:
            print("coverage.json has no seals: it was written by an older prove.py; run prove.py once to re-seal")
            bad = True
        elif raw is not None and "templates" not in raw:
            print("coverage.json has no template results: it was written by an older prove.py; run prove.py once to re-seal")
            bad = True
        elif old != res:
            print("coverage.json differs from this run: a rule was added, dropped or stopped being caught, "
                  "or its text, check, enforcer config, probes, exceptions, units or covers changed since it was proven")
            bad = True
    else:
        if a.rule and os.path.exists(manifest):  # one rule: update its line, keep the rest
            old = json.load(open(manifest))
            old.setdefault("rules", {}).update(res["rules"])
            old.setdefault("sealed", {}).update(res["sealed"])
            if a.rule not in res["sealed"]:  # demoted to candidate: its old seal would vouch for an exam nothing trusts
                old["sealed"].pop(a.rule, None)
            old.setdefault("decided", {}).update(res["decided"])
            if a.rule not in res["decided"]:  # now enforced: its seal replaces the decision
                old["decided"].pop(a.rule, None)
            old.setdefault("templates", {}).update(res.get("templates", {}))
            old["clean"] = res["clean"]
            res = old
        json.dump(res, open(manifest, "w"), indent=2, sort_keys=True)
        open(manifest, "a").write("\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
