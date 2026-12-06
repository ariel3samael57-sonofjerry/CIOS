#!/bin/sh
# Job #839: Skynet bytecode VM verifier (stack depth + jump targets).
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=c11 -Wall -Wextra -Werror -O2 -o "$out/vm" lang/skynet/vm.c
"$out/vm"
cc -std=c11 -g -fsanitize=address,undefined -fno-sanitize-recover=all -o "$out/vm-san" lang/skynet/vm.c 2>/dev/null && "$out/vm-san" >/dev/null
