#!/bin/sh
# Job #2550: keep docs/queue/document-skynet-boot-sequence-for-m0-mil.md honest.
# Checks the kernel_main call order, the boot constants and the cited files.
set -eu
cd "$(dirname "$0")/.."
k=kernel/kernel.c
doc=docs/queue/document-skynet-boot-sequence-for-m0-mil.md
[ -f "$doc" ] || { echo "missing $doc"; exit 1; }
prev=0
for fn in journal_init mb2_parse cpu_init fb_init gdt_init idt_init gdt_load_tss pit_init \
          proc_init service_load_units recover_boot service_apply_units learn_export \
          pmm_init pmm_portable_init fb_map vfs_init fd_init evolve_init block_init diskfs_mount \
          net_init cc_compile recover_mark_clean shell_run; do
    line=$(grep -n "^[[:space:]]*\(if (\)\?${fn}(" "$k" | head -1 | cut -d: -f1)
    [ -n "$line" ] || { echo "kernel_main no longer calls $fn"; exit 1; }
    [ "$line" -gt "$prev" ] || { echo "order changed at $fn (line $line <= $prev)"; exit 1; }
    prev=$line
done
grep -q "0x36d76289" "$k" || { echo "magic check moved"; exit 1; }
grep -q "dd 0xE85250D6" boot/entry.asm || { echo "mb2 header changed"; exit 1; }
grep -q "mov eax, 0x83" boot/entry.asm || { echo "2 MiB identity map changed"; exit 1; }
grep -q "\. = 64M;" boot/linker.ld || { echo "load address changed"; exit 1; }
grep -q "files\[i\].used = 0;" kernel/vfs.c || { echo "vfs_init no longer clears files (update finding 1)"; exit 1; }
for f in boot/grub.cfg boot/limine.conf kernel/heap.c kernel/recover.c kernel/learn.c kernel/service.c \
         kernel/boot_memory_map_parser.c tests/host/boot_memory_map.c test/boot_memory_map_test.c \
         test/skynet_m0_bytecode_loop.c docs/os/VFS.md skynet/boot/elf_validator.c docs/ROADMAP.md; do
    [ -e "$f" ] || { echo "cited file missing: $f"; exit 1; }
    grep -q "$f" "$doc" || { echo "doc no longer cites $f"; exit 1; }
done
echo "boot sequence doc: ok"
