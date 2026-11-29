#pragma once
#include <stdint.h>
#include "vnode.h"

/* Vnode metadata (#200) + ops link (#131). The ramfs entry (struct
   vfs_file in vfs.c) carries these fields; struct vnode is the public
   view of them. A vnode with ops == 0 is a plain metadata view (as
   returned by vfs_get_vnode); a live vnode always has ops set. */
#define VFS_PERM_R  4
#define VFS_PERM_W  2
#define VFS_PERM_X  1
#define VFS_MODE_FILE 0644
#define VFS_MODE_DIR  0755
struct vnode {
    uint32_t mode; /* Unix-style permission bits, e.g. 0644 */
    int uid;       /* owner uid */
    int gid;       /* owner gid */
    const struct vnode_ops *ops; /* fs operations, 0 for a metadata view */
    void *data;    /* fs-private (ramfs: file slot index) */
    int refcount;  /* reserved for future vnode lifetime management */
    uint32_t flags; /* VN_* (see vnode.h) */
};

/* M8: vnode metadata. The ramfs entry (struct vfs_file in vfs.c) carries
   these fields; struct vnode is the public view of them. */
#define VFS_PERM_R  4
#define VFS_PERM_W  2
#define VFS_PERM_X  1
#define VFS_MODE_FILE 0644
#define VFS_MODE_DIR  0755
struct vnode {
    uint32_t mode; /* Unix-style permission bits, e.g. 0644 */
    int uid;       /* owner uid */
    int gid;       /* owner gid */
};

void vfs_init(void);
int  vfs_list(char *out, int max);
int  vfs_list_cwd(char *out, int max); /* names in current directory only */
int  vfs_read(const char *path, char *buf, int max);
int  vfs_write(const char *path, const char *data, int len);
int  vfs_unlink(const char *path); /* Phase AT */
int  vfs_read_raw(const char *path, uint8_t *buf, int max);
int  vfs_is_dir(const char *path); /* 1 if path names a directory, 0 otherwise */
int  vfs_put_blob(const char *path, const uint8_t *data, uint32_t len);
int  vfs_mkdir(const char *path);
int  vfs_chdir(const char *path);
/* Permission check against the current proc's effective ids (M8 #199).
   Returns 0 allowed, -1 denied, -2 no such file. Root (euid 0) passes. */
int  vfs_permission(const char *path, int perm);
int  vfs_get_vnode(const char *path, struct vnode *out);
int  vfs_set_mode(const char *path, uint32_t mode); /* root only */
int  vfs_chown(const char *path, int uid, int gid); /* root only */

const char *vfs_getcwd(void);
/* Resolve relative/absolute to normalized absolute path into dst */
int  vfs_resolve(const char *path, char *dst, int max);

/* #131: mount table. Mount the fs rooted at `root` on absolute `path`
   ("/disk"); the mount point itself need not exist in the parent fs —
   the mount shadows that name. Path walk (vfs_lookup) crosses mounts:
   the longest matching mount point wins. Returns 0 or -1. */
int  vfs_mount(const char *path, struct vnode *root);
int  vfs_unmount(const char *path);
/* Walk `path` component by component from the root, crossing mounts,
   and return the vnode for it (borrowed: owned by its fs), or NULL. */
struct vnode *vfs_lookup(const char *path);
int  vfs_mount_list(char *out, int max); /* one "/mp" per line */
