#!/usr/bin/env bash
# One-command updater for the ELEC50002 Interactive Visualizers site.
#
# Usage:
#   ./demos_site/update_site.sh                          # Sync demos + rebuild index & Canvas snippets
#   ./demos_site/update_site.sh --serve                  # Sync + preview locally at http://localhost:8000
#   ./demos_site/update_site.sh --push "Commit message"  # Sync + git commit & push to GitHub Pages

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=== Syncing ELEC50002 Interactive Demos ==="
python3 "$SCRIPT_DIR/sync_demos.py"

case "${1:-}" in
  --serve)
    PORT="${2:-8000}"
    echo ""
    echo "Serving demos_site/docs at http://localhost:${PORT} (Ctrl+C to stop)"
    cd "$SCRIPT_DIR/docs"
    exec python3 -m http.server "$PORT"
    ;;
  --push)
    MSG="${2:-Update ELEC50002 interactive demos}"
    cd "$SCRIPT_DIR"
    if [ ! -d ".git" ]; then
      echo "ERROR: demos_site is not initialized as a git repo yet. See demos_site/README.md."
      exit 1
    fi
    git add -A
    if git diff --cached --quiet; then
      echo "No changes to commit — site is already up to date."
      exit 0
    fi
    git commit -m "$MSG"
    if git remote get-url origin >/dev/null 2>&1; then
      git push
      echo "Pushed to GitHub! GitHub Pages will refresh within ~1 minute."
    else
      echo "Committed locally. Add your GitHub remote once (see demos_site/README.md), then run: git push -u origin main"
    fi
    ;;
  "")
    echo ""
    echo "Done! Next:"
    echo "  - Preview locally:  ./demos_site/update_site.sh --serve"
    echo "  - Publish updates:  ./demos_site/update_site.sh --push \"Your update note\""
    ;;
  *)
    echo "Usage: $0 [--serve [port] | --push \"commit message\"]"
    exit 1
    ;;
esac
