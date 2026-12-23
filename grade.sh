#!/usr/bin/env bash
# Usage: ./grade.sh path/to/reconcile.py
# Exit codes: 0 pass, 1 fail, anything else means the grader could not run.
set -euo pipefail

if [[ $# -ne 1 || ! -f $1 ]]; then
  echo "usage: $0 path/to/reconcile.py" >&2
  exit 2
fi

root=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$1" "$work/reconcile.py"
chmod 755 "$work"
chmod 644 "$work/reconcile.py"

docker build --quiet --tag gradebox "$root" >/dev/null || exit 2

docker run --rm --network none --memory 256m --cpus 1 --pids-limit 64 \
  --security-opt no-new-privileges \
  --volume "$work:/submission:ro" gradebox
