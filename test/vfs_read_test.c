#include "vfs.h"

int test_vfs_read(void) {
	char buf[8];
	return vfs_read(0, buf, sizeof(buf)) == 0 ? 0 : 1;
}
