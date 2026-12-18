#!/usr/bin/env bash
# Secret guard: scans the user prompt for likely secrets and blocks the turn
# if one is pasted. Exit 2 = block; exit 0 = allow.
# Input: JSON on stdin with a "prompt" field.
set -euo pipefail

input="$(cat || true)"

# Extract the prompt text (best-effort; works with python3 or plain grep).
prompt=""
if command -v python3 >/dev/null 2>&1; then
  prompt="$(printf '%s' "$input" | python3 -c 'import json,sys
try:
    d=json.load(sys.stdin)
    print(d.get("prompt",""))
except Exception:
    print("")')"
fi
[ -z "$prompt" ] && prompt="$input"

violation=""

check() {
  local label="$1" pattern="$2"
  if printf '%s' "$prompt" | grep -Eq "$pattern"; then
    violation="$label"
    return 1
  fi
  return 0
}

check "OpenAI-style API key (sk-...)" 'sk-[A-Za-z0-9_-]{20,}' || exit 2
check "GitHub token (ghp_/gho_/ghs_/github_pat_)" '(ghp_|gho_|ghs_|ghu_|github_pat_)[A-Za-z0-9_]{20,}' || exit 2
check "AWS access key id" 'AKIA[0-9A-Z]{16}' || exit 2
check "Generic assignment of a secret-looking value" '(api[_-]?key|secret|token|password)[[:space:]]*[:=][[:space:]]*["'"'"']?[A-Za-z0-9/+_-]{20,}' || exit 2
check "Private key block" 'BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY' || exit 2

exit 0