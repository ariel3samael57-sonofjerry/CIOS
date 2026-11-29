#pragma once
#include <stdint.h>

/*
 * Vnode ops table (CIOS dev queue job #131).
 *
 * The header job #130 never landed (its branch is missing from all
 * repos), so this job carries the ops table its mount table needs.
 * struct vnode itself lives in kernel/include/vfs.h (job #200 gave it
 * mode/uid/gid there); this header only defines the ops table that
 * hangs off it. A vnode is a filesystem-owned stable object: ramfs
 * keeps one per file slot, AIFS one per directory entry. Callers
 * borrow the pointer for synchronous use; the owning fs frees it.
 *
 * Conventions: lookup() takes a single component (no '/'). read()
 * and write() are offset-based and return bytes transferred or -1;
 * write() at offset 0 replaces the file (truncate + write), which is
 * the only mode the ramfs/AIFS backends support for now. readdir()
 * writes '\n'-separated single-segment names. All ops return 0 on
 * success, -1 on error, unless stated otherwise.
 */

struct vnode;

struct vnode_ops {
    int (*lookup)(struct vnode *dir, const char *name, struct vnode **out);
    int (*read)(struct vnode *vn, uint8_t *buf, uint32_t len, uint32_t off);
    int (*write)(struct vnode *vn, const uint8_t *buf, uint32_t len, uint32_t off);
    int (*readdir)(struct vnode *dir, char *out, uint32_t max);
    int (*mkdir)(struct vnode *dir, const char *name);
    int (*create)(struct vnode *dir, const char *name);
    int (*unlink)(struct vnode *dir, const char *name);
};

/* vnode flags (struct vnode.flags, vfs.h). */
#define VN_DIR 0x1u
