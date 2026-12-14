#include <stddef.h>

ssize_t vfs_read(void *f, void *buf, size_t len)
{
	(void)f; (void)buf; (void)len;
	return 0;
}
#include <stdint.h>

struct vfs_node {
    uint32_t flags;
};

void vfs_init(void) {
}
