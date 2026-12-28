#!/usr/bin/env sh
set -eu

# Configuration
QEMU=qemu-system-x86_64
IMG=images/cios.img
TIMEOUT=120
MEM=256M
CPU=host
SMP=1

# Run QEMU with TCG, minimal resources, serial to stdout, user networking only.
# Capture output and enforce timeout.
if ! timeout "${TIMEOUT}" "${QEMU}" \
    -machine accel=tcg \
    -cpu "${CPU}" \
    -m "${MEM}" \
    -smp "${SMP}" \
    -nographic \
    -netdev user,id=net0 -device e1000,netdev=net0 \
    -drive if=none,file="${IMG}",format=raw,id=drv0 \
    -device virtio-blk-pci,drive=drv0,bootindex=0 \
    -serial mon:stdio \
    -monitor none \
    -no-reboot \
    -no-shutdown \
    -display none \
    -device isa-debug-exit,iobase=0xf4,iosize=0x04 \
    2>&1 | grep -q "CIOS>" ; then
    echo "Boot smoke test failed"
    exit 1
fi

echo "Boot smoke test passed"
exit 0

