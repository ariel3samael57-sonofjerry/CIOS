#!/bin/sh
# Job #2577: re-check the source facts quoted in the boot VFS design note.
set -eu
cd "$(dirname "$0")/.."
doc=docs/queue/write-skynet-boot-vfs-stub-design-note.md
fail() { echo "boot vfs note: $1"; exit 1; }
[ -f "$doc" ] || fail "missing $doc"
grep -q "#define VFS_MAX_FILES 48" kernel/vfs.c || fail "VFS_MAX_FILES changed"
grep -q "#define VFS_NAME 64" kernel/vfs.c || fail "VFS_NAME changed"
grep -q "#define VFS_MAX_SIZE 131072" kernel/vfs.c || fail "VFS_MAX_SIZE changed"
grep -q "char tmp\[VFS_MAX_SIZE\];" kernel/vfs.c || fail "vfs_write stack buffer gone (update section 2.2)"
grep -q "files\[i\].used = 0;" kernel/vfs.c || fail "vfs_init no longer clears files (update 2.3)"
grep -q "char     buf\[8192\];" kernel/fd.c || fail "fd buffer size changed (update 2.1)"
grep -q "(int)8192" kernel/fd.c || fail "fd_open read size changed (update 2.1)"
grep -q "#define FD_PROC_MAX 16" kernel/fd.c || fail "FD_PROC_MAX changed"
grep -q "resb 32768" boot/entry.asm || fail "boot stack size changed (update 2.2)"
grep -q "elf_header\[4\] != 1" skynet/boot/elf_validator.c || fail "ELF class check changed (update 2.4)"
grep -q "int vfs_read(int fd, void \*buf, size_t len)" skynet/vfs_read.c || fail "skynet vfs_read stub changed"
grep -q "int  vfs_read(const char \*path, char \*buf, int max);" kernel/include/vfs.h || fail "kernel vfs_read changed"
grep -q "fn read(fd: int, buf: ptr, len: int) -> int;" skynet/vfs.sk || fail "vfs.sk changed"
for f in skynet/vfs.sk skynet/vfs_inode.c skynet/vfs_read.c kernel/include/vfs.h kernel/vfs.c kernel/fd.c skynet/boot/elf_validator.c kernel/kernel.c; do
    [ -f "$f" ] || fail "cited file missing: $f"
    grep -q "$f" "$doc" || fail "doc does not cite $f"
done
echo "boot vfs note: ok"
