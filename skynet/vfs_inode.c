/* SPDX-License-Identifier: MIT */
struct vfs_inode {
	unsigned long i_ino;
	unsigned long i_size;
	int i_mode;
};

static struct vfs_inode vfs_inode_stub;
/* skynet/vfs_inode.c */
struct vfs_inode {
	int ino;
	int mode;
};

struct vfs_inode {
	unsigned long i_ino;
	unsigned long i_size;
};

static struct vfs_inode inode_stub;
typedef struct vfs_inode {
    unsigned long i_ino;
struct vfs_inode {
	uint64_t ino;
	uint32_t mode;
};

    unsigned int i_mode;
    unsigned int i_size;
} vfs_inode_t;

vfs_inode_t *vfs_inode_alloc(void);
void vfs_inode_free(vfs_inode_t *i);
