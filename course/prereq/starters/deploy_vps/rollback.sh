#!/usr/bin/env bash
# Go back to the version that ran before this one:   ./deploy/rollback.sh
set -euo pipefail
cd "$(dirname "$0")"

previous=$(cat .previous 2>/dev/null || true)
[ -n "$previous" ] || { echo "There is no earlier version to go back to"; exit 1; }
exec ./deploy.sh "$previous"
