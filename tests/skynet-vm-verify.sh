#!/bin/sh
# Job #3255 (repair of PR #2045 / queue #839): Skynet bytecode verifier on
# the current vm.c. Builds vm.c's self-test and the loop vectors (which now
# cover the verifier: underflow, overflow, bad opcode, bad jump, depth
# mismatch, loops, step bound, re-verify after edit), then reruns both under
# ASan/UBSan.
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
CC=${CC:-cc}
$CC -std=c11 -Wall -Wextra -Werror -O2 -o "$out/vm" lang/skynet/vm.c
"$out/vm"
$CC -std=c11 -Wall -Wextra -Werror -Wno-missing-field-initializers -O2 -o "$out/vec" tests/skynet_vm_loop_vectors.c
"$out/vec"
if $CC -std=c11 -g -fsanitize=address,undefined -fno-sanitize-recover=all -o "$out/vm-san" lang/skynet/vm.c 2>/dev/null; then
    "$out/vm-san"
    $CC -std=c11 -g -Wno-missing-field-initializers -fsanitize=address,undefined -fno-sanitize-recover=all \
        -o "$out/vec-san" tests/skynet_vm_loop_vectors.c
    "$out/vec-san" >/dev/null
    echo "skynet vm verify: sanitizers ok"
else
    echo "skynet vm verify: sanitizers unavailable, skipped"
fi
echo "skynet vm verify: ok"
