#!/usr/bin/env python3
"""Keep skills readable and well-linked.

  python3 tools/skill-size.py [--max 10000] [--warn 8500] [--ref-warn 7000]

Checks:
- SKILL.md byte size (default warn 8500, fail 10000)
- Frontmatter description length (single-line, |, or >- YAML; <= 1024 chars)
- Reference file byte size warnings (default warn 7000)
- Relative markdown/backtick links to `references/...` and `../<skill>/...`
- Every skill has `evals/trigger.json`
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"`((?:\.\./[a-z-]+/|references/)[A-Za-z0-9_./-]+\.md)`")


def parse_description(text):
    parts = text.split("---", 2)
    if len(parts) < 3:
        return ""
    front = parts[1]
    m = re.search(r"^description:\s*[|>]-?\s*\n((?:[ \t]+.*\n?)+)", front, re.M)
    if m:
        return " ".join(line.strip() for line in m.group(1).splitlines()).strip()
    m = re.search(r"^description:\s*(.+)$", front, re.M)
    return m.group(1).strip() if m else ""


def check_links(skill_dir):
    broken = []
    for md in sorted(skill_dir.rglob("*.md")):
        if "-workspace" in str(md) or "/evals/" in str(md):
            continue
        text = md.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            target = m.group(1)
            if target.startswith("references/"):
                cand = skill_dir / target
            else:
                # ../<skill>/... relative to skill_dir
                cand = (skill_dir / target).resolve()
            if not cand.exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    return broken


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=10000)
    ap.add_argument("--warn", type=int, default=8500)
    ap.add_argument("--ref-warn", type=int, default=7000)
    a = ap.parse_args()

    rows, bad, long_desc, missing_eval, broken_links, big_refs = [], [], [], [], [], []
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        sdir = p.parent
        name = sdir.name
        size = p.stat().st_size
        rows.append((size, name))
        if size > a.max:
            bad.append((size, name))
        desc = parse_description(p.read_text(encoding="utf-8"))
        if not 0 < len(desc) <= 1024:
            long_desc.append(f"{name} ({len(desc)})")
        if not (sdir / "evals" / "trigger.json").exists():
            missing_eval.append(name)
        broken_links.extend(check_links(sdir))
        refs_dir = sdir / "references"
        if refs_dir.is_dir():
            for ref in sorted(refs_dir.rglob("*.md")):
                rsize = ref.stat().st_size
                if rsize > a.ref_warn:
                    big_refs.append((rsize, str(ref.relative_to(ROOT))))

    for size, name in sorted(rows, reverse=True):
        mark = "FAIL" if size > a.max else ("warn" if size > a.warn else "ok")
        print(f"{mark:<4} {size:6d}  {name}")

    if big_refs:
        print(f"\nreferences over {a.ref_warn} bytes (consider splitting):")
        for rsize, rel in sorted(big_refs, reverse=True):
            print(f"  warn {rsize:6d}  {rel}")

    if long_desc:
        print(f"\ndescription missing or over 1024 characters: {', '.join(long_desc)}")
    if missing_eval:
        print(f"\nmissing evals/trigger.json: {', '.join(missing_eval)}")
    if broken_links:
        print("\nbroken reference links:")
        for b in broken_links:
            print(f"  {b}")
    if bad:
        print(f"\nover {a.max} bytes: {', '.join(n for _, n in bad)}")
        print("move detail to references/ and point to it from the step that needs it")

    if bad or long_desc or missing_eval or broken_links:
        sys.exit(1)
    print(f"\nall skill bodies under {a.max} bytes, descriptions valid, links intact, trigger evals present")


if __name__ == "__main__":
    main()
