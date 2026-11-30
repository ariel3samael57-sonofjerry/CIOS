#!/usr/bin/env python3
"""Generate a checked-in userland ELF blob (kernel/user_<name>_blob.c)
from a linked userland ELF.

Usage: make-user-blob.py <name> <elf> <out>
  <name>  short name, e.g. launcher  -> user_launcher_elf
  <elf>   linked ELF (ld -T userland/link.ld)
  <out>   output .c file (kernel/user_<name>_blob.c)

Format matches the existing checked-in blobs (xxd -i style, 12 bytes
per line). Rebuild a userland program with:
  cc <kernel CFLAGS> -Iuserland -c userland/<name>.c -o /tmp/<name>.o
  ld -T userland/link.ld -o /tmp/<name>.elf /tmp/<name>.o
  tools/make-user-blob.py <name> /tmp/<name>.elf kernel/user_<name>_blob.c
Then add kernel/user_<name>_blob.c to Makefile C_SRCS and register
bin/<name> in kernel/vfs.c (vfs_put_blob).
"""
import sys


def main():
    name, elf_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(elf_path, "rb") as f:
        data = f.read()
    lines = []
    lines.append("/* auto-generated %s ELF blob */" % name)
    lines.append("#include <stdint.h>")
    lines.append("const uint8_t user_%s_elf[] = {" % name)
    for i in range(0, len(data), 12):
        chunk = data[i:i + 12]
        lines.append("    " + ", ".join("0x%02x" % b for b in chunk) + ",")
    lines.append("};")
    lines.append("const uint32_t user_%s_elf_len = %d;" % (name, len(data)))
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("%s: %d bytes" % (out_path, len(data)))


if __name__ == "__main__":
    main()
