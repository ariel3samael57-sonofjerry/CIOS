#!/bin/sh
set -e
QEMU="qemu-system-x86_64 -kernel build/cios.elf -m 128 -nographic"
$QEMU -append "gui=terminal,files,editor,settings,fallback" -serial stdio | tee /tmp/qemu.log
grep -q "fallback boot:ok" /tmp/qemu.log
grep -q "Terminal:ok" /tmp/qemu.log
grep -q "Files:ok" /tmp/qemu.log
grep -q "Editor:ok" /tmp/qemu.log
grep -q "Settings:ok" /tmp/qemu.log
echo "GUI v1 verify: PASS"
