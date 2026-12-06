#!/bin/sh
# Job #2613: Skynet VM dispatch-loop vectors + vm.c self-test.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/skynet-vm.$$"
trap 'rm -f "$out" "$out.self"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O2 -o "$out.self" lang/skynet/vm.c
"$out.self"
${CC:-cc} -std=c11 -Wall -Wextra -Werror -Wno-missing-field-initializers -O2 -o "$out" tests/skynet_vm_loop_vectors.c
"$out"
