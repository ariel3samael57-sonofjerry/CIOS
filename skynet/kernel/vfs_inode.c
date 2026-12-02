/* basic VFS inode stub for M4 */
struct vfs_inode {
	int ino;
	int mode;
};

struct vfs_inode *vfs_inode_alloc(void) { return 0; }
