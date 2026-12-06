# Skynet boot VFS stub: design note

Job #2577. Paper design note; no code changes. Inputs, all on `main`:
`skynet/vfs.sk`, `skynet/vfs_inode.c`, `skynet/vfs_read.c`,
`kernel/include/vfs.h`, `kernel/vfs.c`, `kernel/fd.c`,
`skynet/boot/elf_validator.c` and the boot order in `kernel/kernel.c`.
It feeds job #2552 ("Implement basic VFS stub interface in Skynet C
backend"). `tests/boot-vfs-note.sh` re-checks the facts quoted here.

## 1. What exists today

| Piece | Shape | Status |
|---|---|---|
| `skynet/vfs.sk` | `interface VFS { mount(path) -> int; open(path) -> int; read(fd, buf: ptr, len) -> int }` | Declaration only. |
| `skynet/vfs_inode.c` | `vfs_inode_t { i_ino, i_mode, i_size }`, `vfs_inode_alloc/free` prototypes | No bodies. |
| `skynet/vfs_read.c` | `int vfs_read(int fd, void *buf, size_t len)`, always returns 0 | Stub. **Name clash**: the kernel's `vfs_read` is path-based. |
| `kernel/vfs.c` | Flat ramfs: `VFS_MAX_FILES` 48, `VFS_NAME` 64, `VFS_MAX_SIZE` 131072 (128 KiB), static `storage[48][128 KiB]` (6 MiB of .bss) | Working, path-based, no inodes. |
| `kernel/fd.c` | Per-process fd tables (`FD_PROC_MAX` 16). `fd_open` copies the file into the fd's own `buf[8192]` | Working. |

So the kernel already has a usable path API. The Skynet side is three
unrelated stubs that disagree with each other and with the kernel. One is
fd-based with `size_t`, one is path-based with `int`, and an inode type
has no lookup.

## 2. Problems the stub must not inherit

Read from source; to be confirmed on a test VM.

1. **8 KiB truncation through fds.** `fd_open` calls
   `vfs_read_raw(path, buf, 8192)`, so any file above 8 KiB is cut short
   without an error when read through an fd. ELF user binaries in the ramfs
   (`bin/compositor`, `bin/httpserv`, …) can exceed that.
2. **128 KiB stack buffer in `vfs_write`.** It declares
   `char tmp[VFS_MAX_SIZE]` on the stack. `kernel_main` runs on the 32 KiB
   boot stack (`boot/entry.asm`) and calls `vfs_write` early (service units,
   boot marker). A 128 KiB local on a 32 KiB stack overruns into whatever
   precedes the stack in `.bss`.
3. **Writes before `vfs_init` are wiped.** `vfs_init` clears every
   `files[i].used` (see #2550, finding 1).
4. **ELF validator rejects 64-bit images.** `validate_elf_header` requires
   `e_ident[EI_CLASS] == 1` (ELFCLASS32). CIOS is x86_64, so its user
   programs are ELFCLASS64 (2).
5. **Name collision.** Skynet's `vfs_read(int fd, …)` and the kernel's
   `vfs_read(const char *path, …)` cannot link into one image.

## 3. Proposed boot VFS stub contract (M0)

Scope: read-only, path-based, in-memory, enough for boot to load config
files and user ELFs. No writes, no mount table, no block devices.

```c
/* skynet/include/sky_vfs.h (proposed) */
#include <stddef.h>
#include <stdint.h>

typedef struct sky_vnode {
    uint32_t ino;      /* index in the backing table, stable for one boot */
    uint32_t mode;     /* SKY_VFS_REG or SKY_VFS_DIR */
    uint32_t size;     /* bytes */
} sky_vnode_t;

enum { SKY_VFS_REG = 1, SKY_VFS_DIR = 2 };
enum { SKY_OK = 0, SKY_ENOENT = -2, SKY_EISDIR = -21, SKY_EINVAL = -22,
       SKY_ENAMETOOLONG = -36, SKY_ERANGE = -34 };

int sky_vfs_lookup(const char *path, sky_vnode_t *out);              /* SKY_OK or <0 */
long sky_vfs_pread(const sky_vnode_t *vn, void *buf, size_t len, uint64_t off);
int sky_vfs_readdir(const char *dir, uint32_t index, char *name, size_t max);
```

Rules:

- **Prefix `sky_vfs_`** so nothing collides with the kernel `vfs_*`
  symbols. `skynet/vfs_read.c` is renamed and implemented on top of
  `sky_vfs_pread`.
- **Positional reads** (`pread` with an offset) instead of per-fd snapshots,
  so the caller decides buffering and no size cap is hidden. A read past EOF
  returns 0. `len == 0` returns 0. A NULL `buf` with `len > 0` returns
  `SKY_EINVAL`.
- **Errors are negative codes**, never silent truncation. A path longer than
  `VFS_NAME - 1` returns `SKY_ENAMETOOLONG`.
- **Paths** use the kernel's `vfs_resolve` rules (repeated `/` collapses,
  `.` is dropped, `..` clamps at root). Lookup is exact after resolution.
- **Backend for M0**: a thin adapter over `kernel/vfs.c`. `lookup` maps to
  `find_exact`, and `ino` is the table index. `pread` copies from
  `files[idx].data + off` (it needs one small exported accessor in
  `kernel/vfs.c`). No second copy of the data.
- `skynet/vfs.sk` is updated to match: `lookup(path) -> Result`,
  `pread(node, buf, len, off) -> int`. `mount` is dropped until a real
  mount table exists.

## 4. Fixes to schedule with or before #2552

Each is a separate small job, tested on host first, then in a QEMU test VM:

1. `vfs_write`: write straight into `storage[idx]` (or use a static scratch
   buffer) instead of a 128 KiB stack array.
2. `fd_open`/`fd_read`: read through `vfs_read_raw` at an offset (or the
   new `sky_vfs_pread`) instead of an 8 KiB snapshot. Or fail with an
   error when the file is larger than the buffer.
3. Move `vfs_init` before the first ramfs write in `kernel_main` (#2550).
4. `validate_elf_header`: accept ELFCLASS64 (`e_ident[4] == 2`) and check
   `e_machine == 62` (x86-64).

## 5. Tests for #2552 (host, no boot)

- Lookup: existing file, directory, missing file, `..` above root, overlong
  name.
- `pread` at offset 0, in the middle, exactly at EOF and past EOF; a file
  larger than 8 KiB read in 4 KiB chunks must match byte for byte.
- `readdir` is stable and complete for `bin/`.
- Link check: an object with both kernel `vfs.c` and the Skynet stub links
  without duplicate symbols.

## 6. Out of scope

Writes, permissions, mount points, block-backed files (AIFS/diskfs), page
cache. Paper/test VM only; nothing here boots on EC2.
