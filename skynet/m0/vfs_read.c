#include <stddef.h>
#include <stdint.h>

int vfs_read(uintptr_t addr, void *buf, size_t len) {
	(void)addr;
	(void)buf;
	(void)len;
	return 0;
}
