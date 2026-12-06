/* SPDX-License-Identifier: MIT */
struct vfs_inode_cache { int stub; };
static struct vfs_inode_cache cache;
void vfs_inode_cache_init(void) { cache.stub = 0; }
int vfs_inode_cache_get(int ino) { return cache.stub; }
