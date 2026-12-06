typedef struct vfs_inode {
    unsigned long i_ino;
    unsigned long i_size;
    unsigned int i_mode;
} vfs_inode_t;

vfs_inode_t *vfs_inode_alloc(void);
void vfs_inode_free(vfs_inode_t *ino);
