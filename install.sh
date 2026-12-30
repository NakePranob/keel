#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$REPO_DIR/skills"
MODE="link"
FORCE=0
TARGET=""

usage() {
  cat <<'EOF'
Usage: ./install.sh <target|path> [--link|--copy] [--force]

Targets:
  antigravity          ~/.gemini/config/skills
  antigravity-project  .agents/skills
  agents               ~/.agents/skills
  agents-project       .agents/skills
  claude               ~/.claude/skills
  claude-project       .claude/skills
  codex                ~/.codex/skills
  codex-project        .agents/skills
  copilot              ~/.copilot/skills
  copilot-project      .github/skills
  cursor-project       .cursor/skills
  gemini               ~/.gemini/skills
  gemini-project       .gemini/skills
  <path>               any custom skills directory

Options:
  --link   symlink each skill folder to this clone (default; git pull updates all agents)
  --copy   copy full skill trees (for committing into a team repo or Windows/sandboxes)
  --force  replace existing real directories when using --link
EOF
}

for arg in "$@"; do
  case "$arg" in
    --link) MODE="link" ;;
    --copy) MODE="copy" ;;
    --force) FORCE=1 ;;
    -h|--help) usage; exit 0 ;;
    *)
      if [[ -n "$TARGET" ]]; then
        echo "error: unexpected extra argument: $arg" >&2
        usage >&2
        exit 2
      fi
      TARGET="$arg"
      ;;
  esac
done

if [[ -z "$TARGET" ]]; then
  usage >&2
  exit 2
fi

case "$TARGET" in
  antigravity) DEST="$HOME/.gemini/config/skills" ;;
  antigravity-project|agents-project|codex-project) DEST="$PWD/.agents/skills" ;;
  agents) DEST="$HOME/.agents/skills" ;;
  claude) DEST="$HOME/.claude/skills" ;;
  claude-project) DEST="$PWD/.claude/skills" ;;
  codex) DEST="$HOME/.codex/skills" ;;
  copilot) DEST="$HOME/.copilot/skills" ;;
  copilot-project) DEST="$PWD/.github/skills" ;;
  cursor-project) DEST="$PWD/.cursor/skills" ;;
  gemini) DEST="$HOME/.gemini/skills" ;;
  gemini-project) DEST="$PWD/.gemini/skills" ;;
  *) DEST="$TARGET" ;;
esac

if [[ ! -d "$SRC_DIR" ]]; then
  echo "error: skills directory not found at $SRC_DIR" >&2
  exit 1
fi

skills=()
for dir in "$SRC_DIR"/*/; do
  name="$(basename "$dir")"
  if [[ -f "$dir/SKILL.md" ]]; then
    skills+=("$name")
  fi
done

if [[ "${#skills[@]}" -eq 0 ]]; then
  echo "error: no skills found under $SRC_DIR" >&2
  exit 1
fi

mkdir -p "$DEST"

for name in "${skills[@]}"; do
  src="$SRC_DIR/$name"
  dst="$DEST/$name"

  if [[ "$MODE" == "link" ]]; then
    if [[ -L "$dst" ]]; then
      rm "$dst"
    elif [[ -e "$dst" ]]; then
      if [[ "$FORCE" -eq 1 ]]; then
        rm -rf "$dst"
      else
        echo "error: $dst exists as a real directory/file (pass --force to replace it with a symlink, or use --copy)" >&2
        exit 1
      fi
    fi
    ln -s "$src" "$dst"
  else
    rm -rf "$dst"
    cp -R "$src" "$dst"
    find "$dst" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find "$dst" -type f -name "*.pyc" -delete 2>/dev/null || true
  fi
done

echo "Installed ${#skills[@]} keel skills ($MODE) -> $DEST"

# Verify: all skills present with SKILL.md + cross-skill reference files intact
missing=0
for name in "${skills[@]}"; do
  if [[ ! -f "$DEST/$name/SKILL.md" ]]; then
    echo "error: missing $DEST/$name/SKILL.md" >&2
    missing=1
  fi
done

for rel in \
  "govern/references/record.md" \
  "review/references/run.md" \
  "audit/scripts/scan.py" \
  "audit/scripts/test_scan.py"; do
  if [[ ! -f "$DEST/$rel" ]]; then
    echo "error: missing $DEST/$rel" >&2
    missing=1
  fi
done

if [[ "$missing" -ne 0 ]]; then
  exit 1
fi

if command -v python3 >/dev/null 2>&1; then
  python3 "$DEST/audit/scripts/test_scan.py" >/dev/null
  echo "Verified: ${#skills[@]} skills, cross-skill refs intact, audit/scripts/test_scan.py passed"
else
  echo "Verified: ${#skills[@]} skills, cross-skill refs intact (warning: python3 not found; audit/tidy scripts need python3)"
fi

echo "Skills: ${skills[*]}"
echo "Next: in your agent run its skill list command (e.g. /skills list) and ask: set up keel for this repo"
echo "Note: Claude Code reads CLAUDE.md (add @AGENTS.md or symlink CLAUDE.md -> AGENTS.md); hooks are Claude Code only (use CI elsewhere)."
