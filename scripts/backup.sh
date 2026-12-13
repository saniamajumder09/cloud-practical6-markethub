#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DB_FILE="$PROJECT_DIR/data/markethub.db"
BACKUP_DIR="$HOME/markethub-backups"

if [[ ! -f "$DB_FILE" ]]; then
    echo "Database not found: $DB_FILE"
    exit 1
fi

mkdir -p "$BACKUP_DIR"

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
BACKUP_FILE="$BACKUP_DIR/markethub-$TIMESTAMP.db"

python3 - "$DB_FILE" "$BACKUP_FILE" <<'PY'
import sqlite3
import sys

source = sqlite3.connect(sys.argv[1])
destination = sqlite3.connect(sys.argv[2])

try:
    source.backup(destination)
    result = destination.execute("PRAGMA integrity_check").fetchone()[0]
    if result != "ok":
        raise RuntimeError(f"Backup integrity check failed: {result}")
finally:
    destination.close()
    source.close()

print("Backup integrity: ok")
PY

date -u +"%Y-%m-%dT%H:%M:%SZ" > "$BACKUP_FILE.timestamp"
sha256sum "$BACKUP_FILE"

echo "Backup created: $BACKUP_FILE"
