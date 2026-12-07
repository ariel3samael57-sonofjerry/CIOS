#include <cios/vfs.h>

int vfs_read_test(void) {
    char buf[8];
    vfs_node_t *n = vfs_lookup("/test");
    return vfs_read(n, buf, 0, 8) == 8 ? 0 : -1;
}
