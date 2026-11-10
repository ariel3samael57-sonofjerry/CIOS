#!/bin/sh
set -e
ROOT=$(dirname "$0")/..
cd "$ROOT"

echo "== build x86_64 =="
make x86_64 tools/mkfs.aifs build/disk.img

echo "== smoke x86_64 (blk+net pci) =="
timeout 22 qemu-system-x86_64 -m 256M -cdrom build/x86_64/aios.iso \
  -serial stdio -display none -no-reboot \
  -drive id=d0,file=build/disk.img,if=none,format=raw \
  -device virtio-blk-pci,drive=d0,disable-modern=on \
  -netdev user,id=n0 -device virtio-net-pci,netdev=n0,disable-modern=on \
  2>/dev/null | tr -d '\r' | tee /tmp/aios-smoke-x86.txt | \
  grep -E 'AIOS |virtio-|diskfs|VFS|fd:|PMM|Init|shell|net:' | head -40

grep -q 'diskfs: OK' /tmp/aios-smoke-x86.txt && echo PASS diskfs || echo FAIL diskfs
grep -q 'virtio-blk-pci' /tmp/aios-smoke-x86.txt && echo PASS blk-pci || echo FAIL blk-pci
grep -q 'virtio-net-pci\|virtio-net mac' /tmp/aios-smoke-x86.txt && echo PASS net || echo WARN net

if command -v aarch64-linux-gnu-gcc >/dev/null 2>&1; then
  echo "== aarch64 =="
  make aarch64 || true
  timeout 6 qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 256M \
    -kernel build/aarch64/aios-kernel.elf -nographic \
    -device ramfb \
    -drive id=d0,file=build/disk.img,if=none,format=raw \
    -device virtio-blk-device,drive=d0 \
    -netdev user,id=n0 -device virtio-net-device,netdev=n0 \
    2>/dev/null | tr -d '\r' | grep -E 'AIOS |PMM|fb:|diskfs|net:|OK' | head -20 || true
else
  echo "== aarch64 skipped (no cross gcc) =="
fi

echo "smoke-all done"
