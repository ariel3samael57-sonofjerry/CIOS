#!/usr/bin/env bash
# CIOS Phase Z — QEMU smoke matrix (serial only)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

ARCH="${1:-x86_64}"
ISO="build/${ARCH}/aios.iso"
TIMEOUT="${TIMEOUT:-25}"

echo "== CIOS CI matrix =="
echo "arch=$ARCH timeout=${TIMEOUT}s"

if [[ ! -f "$ISO" ]]; then
  echo "Building $ARCH..."
  make "$ARCH"
fi

run_serial() {
  local label="$1"; shift
  echo "--- $label ---"
  # shellcheck disable=SC2086
  timeout "$TIMEOUT" qemu-system-x86_64 "$@" -serial stdio -display none -no-reboot 2>/dev/null \
    | tee "/tmp/cios-ci-${label}.log" \
    | tail -n 30 || true
  if grep -qE 'Init complete|Starting full shell|CIOS' "/tmp/cios-ci-${label}.log"; then
    echo "PASS $label"
    return 0
  fi
  echo "FAIL $label (boot marker not found)"
  return 1
}

PASS=0
FAIL=0

if run_serial "boot-iso" -cdrom "$ISO" -m 128; then PASS=$((PASS+1)); else FAIL=$((FAIL+1)); fi
if run_serial "boot-iso-net" -cdrom "$ISO" -m 128 \
  -netdev user,id=n0 -device virtio-net-pci,netdev=n0; then PASS=$((PASS+1)); else FAIL=$((FAIL+1)); fi

echo "== summary: pass=$PASS fail=$FAIL =="
[[ "$FAIL" -eq 0 ]]
