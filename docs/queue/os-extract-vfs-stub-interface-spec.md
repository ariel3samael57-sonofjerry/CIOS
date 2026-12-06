# OS: VFS stub interface spec (as built)

<!-- queue job #2667 (OS, early milestone planning). Written by Grok direct from the source on main: kernel/include/vfs.h and kernel/vfs.c. Every claim below can be checked against those two files. -->

This is the interface that the in-kernel ramfs VFS stub provides today. It is the contract that a future real VFS (mount table, inodes, AIFS or disk backends) has to keep, or deliberately replace. Part 6 lists the gaps that milestone planning should schedule.

## 1. Storage model

| Item | Value (kernel/vfs.c) |
|---|---|
| Backing store | Static table `files[VFS_MAX_FILES]` plus `storage[VFS_MAX_FILES][VFS_MAX_SIZE]` in BSS |
| `VFS_MAX_FILES` | 48 entries (files and directories share the table) |
| `VFS_MAX_SIZE` | 131072 bytes per entry, so 48 × 128 KiB = 6 MiB of BSS reserved up front |
| `VFS_NAME` | 64 bytes for a full canonical path, including the NUL |
| Entry | `{ name, data, size, used, is_dir }` |
| Directories | Entries with `is_dir = 1`. There is no child list; the hierarchy comes only from the path prefix. |
| Current directory | One global `cwd[VFS_NAME]` with no per-process state. `""` means root. |

**Canonical path form.** A canonical path is absolute, has **no leading `/`**, uses single `/` separators, and has no `.` or `..` segments. Root is the empty string. `vfs_getcwd()` is the one place that turns the internal `""` back into `"/"`.

**Seed contents.** `vfs_init()` clears the table, resets `cwd`, and seeds the files `hello.txt`, `readme.txt`, `version`, `motd` and `uname`, plus the directories `bin` and `home`.

## 2. Path resolution

```c
int vfs_resolve(const char *path, char *dst, int max);   /* public, relative to cwd */
int vfs_resolve_at(const char *base, const char *path, char *dst, int max); /* not in vfs.h */
```

- An absolute input (leading `/`) drops any number of leading slashes and ignores `base`.
- A relative input becomes `base + "/" + path`.
- Splitting on `/` collapses repeated slashes. A `.` segment is dropped. A `..` segment pops one segment and clamps at root, so a path can never escape root.
- The result is the segments joined with `/` and written to `dst`, NUL-terminated.
- Return values: `-1` only when `path` or `dst` is NULL or `max < 2`. Otherwise it returns `0`.

**Silent truncation (all of these still return 0):**
- More than 16 segments: segments after the 16th are dropped.
- A segment longer than 63 bytes is cut to 63.
- The working buffer is `VFS_NAME * 2` (128) bytes, so a longer combined input is cut.
- `dst` is cut at `max - 1`.

## 3. Public operations

All operations take either path form, relative or absolute, and resolve it against the global `cwd`.

| Function | Success | Failure | Notes |
|---|---|---|---|
| `void vfs_init(void)` | n/a | n/a | Resets everything; see the seed list in part 1 |
| `int vfs_read(path, char *buf, int max)` | bytes copied, at most `max-1`, NUL-terminated | `-1` if the path is missing or is a directory | Text read; it truncates silently |
| `int vfs_read_raw(path, uint8_t *buf, int max)` | bytes copied, at most `max` | `-1` if missing or a directory | Binary read, no NUL |
| `int vfs_write(path, const char *data, int len)` | `0` | `-1` only if resolve fails | `len < 0` means `data` is a C string. A path ending in `/.` creates a directory. Creates or overwrites the entry. |
| `int vfs_put_blob(path, const uint8_t *data, uint32_t len)` | `0` | `-1` if an argument is NULL, resolve fails, or the table is full | Binary write; `len` is clamped to `VFS_MAX_SIZE` |
| `int vfs_mkdir(path)` | `0` if created or it already exists as a directory | `-1` for root, for an existing file, or if resolve fails | Does not check that the parent exists |
| `int vfs_chdir(path)` | `0` | `-1` if the target is missing or is not a directory | NULL, `""` or root go to root |
| `const char *vfs_getcwd(void)` | `"/"` or the canonical cwd (no leading `/`) | n/a | Returns a pointer to the global; not reentrant |
| `int vfs_unlink(path)` | `0` | `-1` if missing | Frees the slot |
| `int vfs_list_cwd(char *out, int max)` / `vfs_list` | bytes written | n/a | Lists direct children of cwd, one per line, with directories suffixed `/`. Stops early when `out` is full. |

## 4. Error model

There is a single error code, `-1`, and no errno. Callers can't tell "not found" from "is a directory" from "no space". A future VFS should add distinct negative codes (`-ENOENT`, `-EISDIR`, `-ENOSPC`, `-ENAMETOOLONG`) while keeping `-1`-compatible "negative means failure" checks.

## 5. Concurrency and memory

- There is no locking. `files[]`, `storage[]` and `cwd` are plain globals, so it is safe only from one kernel context at a time.
- `vfs_write` copies through a `char tmp[VFS_MAX_SIZE]` **on the stack, which is 128 KiB per call**. That is larger than most kernel stacks and is the riskiest line in the file.
- `vfs_resolve_at` also keeps `parts[16][64]` (1 KiB) on the stack.

## 6. Gaps to schedule (found in the source, not guessed)

1. **Silent write loss.** When the table is full, `vfs_set_ex` returns without storing, and `vfs_write` still returns `0`. `vfs_put_blob` handles the same case correctly with `-1`. The fix is to make `vfs_set_ex` return a status and propagate it.
2. **128 KiB stack buffer in `vfs_write`.** Copy straight into `storage[slot]` instead.
3. **`vfs_unlink` comment versus behaviour.** The comment says "remove a file or empty directory", but the code removes a directory even when entries still exist under its prefix, which leaves orphans that `vfs_list_cwd` can't reach.
4. **No parent check.** `vfs_write("a/b/c", …)` and `vfs_mkdir("x/y")` succeed when `a/b` or `x` doesn't exist.
5. **Truncation reports success** in resolve, read and the path tables (part 2). Over-long names should return a failure such as `-ENAMETOOLONG`.
6. **`vfs_resolve_at` is exported but missing from `vfs.h`.** Either add it to the header or make it `static`.
7. **Global cwd.** A per-process cwd is needed before multi-process shells.
8. **Test gap.** `tests/vfs-resolve.c` exercises a local mock (`vfs_normalize_path`), not `kernel/vfs.c`. A host test should link the real `vfs.c` and assert the behaviour in parts 2–3, including gap 1.

## 7. Compatibility contract for the next VFS

Whatever replaces the stub should keep these:
- the canonical path form in part 1, or a single conversion shim at the boundary
- the signatures in `kernel/include/vfs.h`
- "negative means failure"
- the `/.` directory convention in `vfs_write`, until all callers use `vfs_mkdir`
- the seed files, which the shell and `uname`/`motd` paths read at boot
