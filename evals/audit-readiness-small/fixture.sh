#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
mkdir -p wordcount
cat > pyproject.toml <<'T'
[project]
name = "wordcount"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = []
[project.scripts]
wordcount = "wordcount.cli:main"
T
cat > wordcount/__init__.py <<'PY'
PY
cat > wordcount/cli.py <<'PY'
import sys


def count(text: str) -> int:
    return len(text.split())


def main() -> None:
    print(count(sys.stdin.read()))
PY
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
