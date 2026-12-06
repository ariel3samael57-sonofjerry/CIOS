#!/usr/bin/env bash
set -euo pipefail
grep -q 'console_write("CIOS "' kernel/kernel.c
grep -q "multiboot2" boot/grub.cfg
grep -q "ENTRY(start)" boot/linker.ld
grep -q "kernel_main" boot/entry.asm
python3 recon.py test
echo "Static CIOS kernel tests passed."
