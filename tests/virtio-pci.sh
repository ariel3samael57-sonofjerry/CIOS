#!/bin/sh
# Job #2502: modern virtio PCI transport host test + freestanding compile
# with the kernel's x86_64 CFLAGS.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/virtio-pci.$$"
trap 'rm -f "$out" "$out.o"' EXIT
${CC:-cc} -std=gnu11 -Wall -Wextra -Werror -O2 -o "$out" tests/virtio_pci_test.c kernel/virtio_pci.c
"$out"
${CC:-cc} -std=gnu11 -ffreestanding -fno-stack-protector -fno-pie -mno-red-zone -m64 \
    -Wall -Wextra -Werror -O2 -mno-sse -mno-sse2 -mno-mmx -Ikernel/include \
    -c kernel/virtio_pci.c -o "$out.o"
echo "virtio_pci.c freestanding compile: ok"
