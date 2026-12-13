#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKUP_FILE="${1:-}"

if [[ -z "$BACKUP_FILE" || ! -f "$BACKUP_FILE" ]]; then
    echo "Usage: $0 /path/to/backup.db"
    exit 1
fi

python3 - "$BACKUP_FILE" <<'PY'
import sqlite3
import sys

db = sqlite3.connect(sys.argv[1])
try:
    result = db.execute("PRAGMA integrity_check").fetchone()[0]
    if result != "ok":
        raise SystemExit(f"Backup integrity check failed: {result}")
    print("Backup integrity: ok")
finally:
    db.close()
PY

echo "Stopping MarketHub..."
cd "$PROJECT_DIR"
sudo docker compose down

echo "Preserving the current database..."
if [[ -f data/markethub.db ]]; then
    sudo cp data/markethub.db "data/markethub-before-restore-$(date -u +%Y%m%dT%H%M%SZ).db"
fi

echo "Restoring backup..."
sudo install -m 0644 "$BACKUP_FILE" data/markethub.db

echo "Starting MarketHub..."
sudo docker compose up -d

echo "Restore copy completed. Verify application health and data through the API."
