#!/usr/bin/env bash
set -euo pipefail
grep -q "AIOS Bootstrap Kernel" kernel/kernel.c
grep -q "multiboot2" boot/grub.cfg
grep -q "ENTRY(start)" boot/linker.ld
grep -q "kernel_main" boot/entry.asm
echo "Static AIOS kernel tests passed."
