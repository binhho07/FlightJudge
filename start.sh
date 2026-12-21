#!/bin/bash
# FlightJudge launcher: starts the offline judge UI on http://127.0.0.1:8765/
#   ./start.sh                 start and open the browser
#   ./start.sh --port 9000     use another port
#   ./start.sh --no-open       do not open the browser
#   ./start.sh --workers 1     run tests one at a time (most faithful timings)
# Everything runs locally; no network access is needed or used.
set -euo pipefail
cd "$(dirname "$0")"

# Homebrew's GNU g++ (needed for bits/stdc++.h) lives here on Apple Silicon / Intel Macs.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

PORT=8765
OPEN=1
EXTRA=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --port) PORT="$2"; shift 2 ;;
    --no-open) OPEN=0; shift ;;
    --workers) EXTRA+=(--workers "$2"); shift 2 ;;
    -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done

PY="$(command -v python3 || true)"
if [[ -z "$PY" ]]; then echo "python3 not found. Install the Xcode Command Line Tools or Python 3.9+."; exit 1; fi
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
  echo "Python 3.9+ is required (found $("$PY" --version 2>&1))."; exit 1
fi

# Finder sometimes drops a .DS_Store into problems/, which judge.py would treat as a problem.
rm -f problems/.DS_Store

if [[ -z "${CXX:-}" ]] && ! compgen -G "/opt/homebrew/bin/g++-[0-9]*" >/dev/null && ! compgen -G "/usr/local/bin/g++-[0-9]*" >/dev/null; then
  echo "Note: no Homebrew GNU g++ found. Apple clang may lack bits/stdc++.h; set CXX to a GNU g++ if compiles fail."
fi

if [[ $OPEN -eq 1 ]]; then
  ( for _ in $(seq 1 50); do
      if curl -fsS -o /dev/null "http://127.0.0.1:$PORT/api/status" 2>/dev/null; then open "http://127.0.0.1:$PORT/"; exit 0; fi
      sleep 0.2
    done ) &
fi
exec "$PY" fj.py serve --port "$PORT" ${EXTRA[@]+"${EXTRA[@]}"}
