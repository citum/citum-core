#!/usr/bin/env bash
# Regenerate docs/demo.html from docs/demo.djot.
# Usage: ./scripts/build-demo.sh [style]
#   style defaults to styles/embedded/chicago-author-date-18th.yaml
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$SCRIPT_DIR/.."

cd "$ROOT"
STYLE="${1:-styles/embedded/chicago-author-date-18th.yaml}"
cargo run --quiet --bin citum -- render doc docs/demo.djot -s "$STYLE" -b docs/demo-refs.yaml -f html \
  | node scripts/build-demo-page.js "$STYLE"
node scripts/build-layout.js
