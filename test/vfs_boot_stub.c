#include <stdint.h>

int vfs_boot_init(void) {
    return 0;
}

int vfs_boot_mount(const char *path) {
    (void)path;
    return 0;
}
