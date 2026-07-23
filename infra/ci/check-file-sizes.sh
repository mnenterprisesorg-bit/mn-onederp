#!/usr/bin/env bash
# Enforces Coding Standards Section 2 (Maximum File Length): 400 lines
# backend, 300 lines Flutter. Neither ruff nor the Dart analyzer has a
# built-in file-length rule, so this is the mechanical enforcement point
# Coding Standards Section 15 calls "Automated (CI)" for this specific
# rule.
#
# Usage: check-file-sizes.sh <directory> <max-lines>

set -euo pipefail

DIR="${1:?directory argument required}"
MAX_LINES="${2:?max-lines argument required}"

FAILED=0

while IFS= read -r -d '' file; do
    LINES=$(wc -l < "$file")
    if [ "$LINES" -gt "$MAX_LINES" ]; then
        echo "FAIL: $file has $LINES lines (limit: $MAX_LINES) — Coding Standards Section 2"
        FAILED=1
    fi
done < <(find "$DIR" -type f \( -name "*.py" -o -name "*.dart" \) \
    -not -path "*/alembic/versions/*" \
    -not -name "*.g.dart" \
    -not -name "*.freezed.dart" \
    -print0)

if [ "$FAILED" -eq 1 ]; then
    echo ""
    echo "One or more files exceed the Coding Standards file-length limit."
    echo "Split by responsibility (Coding Standards Section 4), not by arbitrary chunking."
    exit 1
fi

echo "All files within the $MAX_LINES-line limit."
