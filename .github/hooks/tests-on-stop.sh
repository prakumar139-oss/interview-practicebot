#!/usr/bin/env bash
# Tests-on-stop: runs backend and frontend test suites when the agent stops.
# Exit 2 blocks completion if any suite fails. Skips suites that are not yet
# scaffolded (no tests directory / no package.json test script).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
failures=()

# Backend: pytest (offline, mocked LLM). Prefer the project venv.
if [ -d "$ROOT/backend/tests" ] && [ -f "$ROOT/backend/pyproject.toml" ]; then
  if [ -x "$ROOT/backend/.venv/bin/python" ]; then
    PY="$ROOT/backend/.venv/bin/python"
  else
    PY="python3"
  fi
  if ! (cd "$ROOT/backend" && "$PY" -m pytest -q >/tmp/ipb-tests-backend.log 2>&1); then
    failures+=("backend pytest (see /tmp/ipb-tests-backend.log)")
  fi
fi

# Frontend: vitest run
if [ -f "$ROOT/frontend/package.json" ]; then
  if ! (cd "$ROOT/frontend" && npm run test -- --run >/tmp/ipb-tests-frontend.log 2>&1); then
    failures+=("frontend vitest (see /tmp/ipb-tests-frontend.log)")
  fi
fi

if [ "${#failures[@]}" -eq 0 ]; then
  echo "tests-on-stop: all available test suites passed (or none scaffolded yet)."
  exit 0
fi

echo "tests-on-stop: BLOCKING completion. Failing suites:" >&2
for f in "${failures[@]}"; do
  echo "  - $f" >&2
done
exit 2