#!/bin/sh
# Restore last night's backup into a scratch directory and prove it opens.
#
#   sudo sh deploy/restore-drill.sh                     # uses the newest local backup
#   sudo sh deploy/restore-drill.sh /var/backups/planner/planner-2026-12-13T031500Z.db.gz
#
# This is the step that turns "we have backups" into "we have a restore". Run it quarterly, and
# write the date in docs/OPERATIONS.md.
set -eu

FILE="${1:-$(ls -t /var/backups/planner/planner-*.db.gz 2>/dev/null | head -1)}"
if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
	echo "no backup file found; pass one as the first argument" >&2
	exit 1
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

gunzip -c "$FILE" > "$WORK/restore.db"

echo "integrity: $(sqlite3 "$WORK/restore.db" 'PRAGMA integrity_check;')"
sqlite3 "$WORK/restore.db" "SELECT 'users', COUNT(*) FROM users
  UNION ALL SELECT 'projects', COUNT(*) FROM projects
  UNION ALL SELECT 'versions', COUNT(*) FROM versions;"

# Boot the product against the copy on a spare port and ask it for health. This proves the schema
# is the one the running code expects, not merely that the file opens.
PLANNER_ENV=dev PLANNER_QUIET=1 PLANNER_DB="$WORK/restore.db" \
	/srv/planner/.venv/bin/python -m planner serve --port 8099 --db "$WORK/restore.db" &
PID=$!
sleep 2
curl -fsS http://127.0.0.1:8099/api/health || { kill "$PID"; echo "the restored file did not boot" >&2; exit 1; }
kill "$PID" 2>/dev/null || true
echo "restore drill passed: $FILE"
