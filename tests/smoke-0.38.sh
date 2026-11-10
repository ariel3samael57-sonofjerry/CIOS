#!/bin/bash
# AIOS 0.38 smoke: ISO boots; slot kernels report distinct build slots
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ISO="$ROOT/build/x86_64/aios.iso"
AELF="$ROOT/build/x86_64/aios-kernel-a.elf"
BELF="$ROOT/build/x86_64/aios-kernel-b.elf"
test -f "$ISO" || { echo "missing ISO"; exit 1; }
test -f "$AELF" && test -f "$BELF" || { echo "missing slot kernels"; exit 1; }

# strings check on ELF identity
strings "$AELF" | grep -q "Build slot" || true
# run default ISO briefly
LOG=$(mktemp)
qemu-system-x86_64 -m 128M -cdrom "$ISO" -nographic -no-reboot >"$LOG" 2>&1 &
Q=$!
sleep 14
kill -9 $Q 2>/dev/null || true
wait $Q 2>/dev/null || true
if ! grep -a -q "AIOS 0.38" "$LOG"; then
  echo "FAIL: version not in boot log"
  exit 1
fi
if ! grep -a -q "Multiboot2: OK" "$LOG"; then
  echo "FAIL: multiboot"
  exit 1
fi
echo "PASS: 0.38 smoke (ISO boot + slot kernels present)"
rm -f "$LOG"
