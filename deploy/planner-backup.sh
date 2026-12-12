#!/bin/sh
# Nightly backup of the planner database, with the checks that make it a backup.
#
#   install -m 755 deploy/planner-backup.sh /usr/local/bin/planner-backup
#   crontab -e   →   15 3 * * * /usr/local/bin/planner-backup >> /var/log/planner-backup.log 2>&1
#
# What it does, in order:
#   1. SQLite's own .backup, which is safe while the server is running (no file copy of a live WAL).
#   2. integrity_check on the copy, not the original: a corrupt copy must fail here, not at 3 a.m.
#   3. gzip, then copy off the machine (rclone remote), so a lost disk is a restore, not a loss.
#   4. keep 30 days locally; the remote keeps its own versioning.
#
# Set PLANNER_DB, PLANNER_BACKUP_DIR, PLANNER_BACKUP_REMOTE (e.g. b2:planner-backups) in the
# environment or in /etc/planner-backup.env, which this script sources when it exists.
set -eu

[ -f /etc/planner-backup.env ] && . /etc/planner-backup.env

DB="${PLANNER_DB:-/var/lib/planner/planner.db}"
DIR="${PLANNER_BACKUP_DIR:-/var/backups/planner}"
REMOTE="${PLANNER_BACKUP_REMOTE:-}"
STAMP="$(date -u +%Y-%m-%dT%H%M%SZ)"

mkdir -p "$DIR"

sqlite3 "$DB" ".backup '$DIR/planner-$STAMP.db'"
CHECK="$(sqlite3 "$DIR/planner-$STAMP.db" 'PRAGMA integrity_check;')"
if [ "$CHECK" != "ok" ]; then
	echo "backup FAILED integrity_check: $CHECK" >&2
	rm -f "$DIR/planner-$STAMP.db"
	exit 1
fi

gzip -9 "$DIR/planner-$STAMP.db"
SIZE="$(wc -c < "$DIR/planner-$STAMP.db.gz" | tr -d ' ')"

if [ -n "$REMOTE" ]; then
	rclone copy "$DIR/planner-$STAMP.db.gz" "$REMOTE/"
fi

find "$DIR" -name 'planner-*.db.gz' -mtime +30 -delete

echo "$(date -u +%FT%TZ) ok $DIR/planner-$STAMP.db.gz ${SIZE}B${REMOTE:+ → $REMOTE}"

# Optional dead-man's switch: if this URL is not pinged for 26 hours, the monitor alerts.
if [ -n "${PLANNER_BACKUP_PING:-}" ]; then
	curl -fsS --max-time 10 "$PLANNER_BACKUP_PING" >/dev/null || true
fi
