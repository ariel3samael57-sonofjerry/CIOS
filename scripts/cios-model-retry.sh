#!/usr/bin/env bash
set -euo pipefail

max_attempts="${CIOS_MODEL_MAX_ATTEMPTS:-3}"
delay="${CIOS_MODEL_RETRY_DELAY:-30}"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

for attempt in $(seq 1 "$max_attempts"); do
  if cios-model "$@" >"$tmp" 2>&1; then
    if ! grep -q 'all backends failed' "$tmp"; then
      cat "$tmp"
      exit 0
    fi
  fi
  if [ "$attempt" -lt "$max_attempts" ]; then
    sleep "$delay"
  fi
done

cat "$tmp"
exit 1
