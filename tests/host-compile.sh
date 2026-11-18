#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

CC="${CC:-cc}"
CFLAGS="${CFLAGS:--std=c11 -ffreestanding -fno-builtin -O2}"
INCLUDES="${INCLUDES:--Iinclude -I.}"

sources=()
if [[ -n "${C_SRCS:-}" ]]; then
  read -r -a sources <<<"$C_SRCS"
elif make -pn >/dev/null 2>&1; then
  while IFS= read -r src; do
    [[ -n "$src" ]] && sources+=("$src")
  done < <(make -pn 2>/dev/null | awk '
    /^C_SRCS[[:space:]]*[:+]?=/ {
      sub(/^C_SRCS[[:space:]]*[:+]?=[[:space:]]*/, "")
      gsub(/\\/, " ")
      print
    }' | tr ' ' '\n' | sed '/^$/d')
fi
if ((${#sources[@]} == 0)); then
  mapfile -t sources < <(git ls-files '*.c')
fi
if ((${#sources[@]} == 0)); then
  echo "host-compile: no C sources found" >&2
  exit 1
fi

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
status=0
for src in "${sources[@]}"; do
  obj="$tmpdir/${src//\//_}.o"
  if ! "$CC" $CFLAGS $INCLUDES -c "$src" -o "$obj"; then
    echo "host-compile: failed: $src" >&2
    status=1
  fi
done
exit "$status"
