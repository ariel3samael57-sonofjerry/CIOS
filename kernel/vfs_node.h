#ifndef KERNEL_VFS_NODE_H
#define KERNEL_VFS_NODE_H

#include <stdint.h>
#include <stdbool.h>

typedef enum {
    VFS_TYPE_FILE,
    VFS_TYPE_DIR,
    VFS_TYPE_SYMLINK,
} vfs_type_t;

struct vfs_node {
    char *name;
    vfs_type_t type;
    uint64_t size;
    bool is_readonly;
    struct vfs_node *parent;
    struct vfs_node **children;
    int num_children;
};

struct vfs_root {
    struct vfs_node *root_dir;
};

#endif // KERNEL_VFS_NODE_H
