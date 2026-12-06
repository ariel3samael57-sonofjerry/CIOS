typedef struct vfs_inode {
    unsigned long i_ino;
    unsigned int i_mode;
    unsigned int i_size;
} vfs_inode_t;

vfs_inode_t *vfs_inode_alloc(void);
void vfs_inode_free(vfs_inode_t *i);
