#!/usr/bin/env bash
# Bouncer: blocks dangerous terminal commands before they run.
# Input: JSON on stdin with toolName/toolInputJson (or command) fields.
# Exit 2 = block; exit 0 = allow.
set -euo pipefail

input="$(cat || true)"

command_text=""
if command -v python3 >/dev/null 2>&1; then
  command_text="$(printf '%s' "$input" | python3 -c 'import json,sys
try:
    d=json.load(sys.stdin)
    ti=d.get("toolInputJson") or d.get("tool_input") or {}
    if isinstance(ti,str):
        ti=json.loads(ti or "{}")
    print(ti.get("command","") or d.get("command",""))
except Exception:
    print("")')"
fi
[ -z "$command_text" ] && exit 0

deny() {
  echo "Blocked by bouncer hook: $1" >&2
  exit 2
}

# Destructive filesystem operations
printf '%s' "$command_text" | grep -Eq 'rm[[:space:]]+-[a-zA-Z]*r[a-zA-Z]*f|rm[[:space:]]+-[a-zA-Z]*f[a-zA-Z]*r' && deny "recursive force delete (rm -rf)"
printf '%s' "$command_text" | grep -Eq 'rm[[:space:]]+-rf?[[:space:]]+/( |$)' && deny "root deletion"
printf '%s' "$command_text" | grep -Eq ':\(\)\{.*\};[[:space:]]*:' && deny "fork bomb"

# Disk / system damage
printf '%s' "$command_text" | grep -Eq 'mkfs|dd[[:space:]]+if=.*of=/dev/' && deny "disk-level command"
printf '%s' "$command_text" | grep -Eq 'chmod[[:space:]]+-R[[:space:]]+777|chown[[:space:]]+-R[[:space:]]+.*[[:space:]]/' && deny "mass permission change"

# Git destructive operations on shared history
printf '%s' "$command_text" | grep -Eq 'git[[:space:]]+push[[:space:]]+.*(--force|-f)([[:space:]]|$)' && printf '%s' "$command_text" | grep -Eq 'main|master' && deny "force push to main/master"
printf '%s' "$command_text" | grep -Eq 'git[[:space:]]+reset[[:space:]]+--hard[[:space:]]+origin' && deny "hard reset to origin"

# Privilege escalation / package tampering
printf '%s' "$command_text" | grep -Eq 'sudo[[:space:]]+(rm|chmod|chown|mkfs|dd)' && deny "sudo with destructive command"
printf '%s' "$command_text" | grep -Eq 'curl[^|]*\|[[:space:]]*(sudo[[:space:]]+)?(ba)?sh' && deny "curl piped to shell"

# Secret exfiltration patterns
printf '%s' "$command_text" | grep -Eq '(cat|printenv|env)[^|]*(\.env|API_KEY|SECRET|TOKEN)[^|]*(curl|nc|wget)' && deny "possible secret exfiltration"

exit 0