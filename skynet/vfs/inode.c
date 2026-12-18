struct vfs_inode {
	unsigned long ino;
	unsigned int mode;
};

struct vfs_inode *vfs_inode_alloc(void) { return 0; }
void vfs_inode_free(struct vfs_inode *i) { (void)i; }
