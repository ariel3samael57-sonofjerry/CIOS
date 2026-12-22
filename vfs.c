#include <stdio.h>

int vfs_read(const char *path, void *buf, size_t count) {
    // Minimal VFS read stub for M3 milestone
    printf("vfs_read called for path: %s\n", path);
    if (count > 0) {
        buf[0] = 'A'; // Dummy data
        return 1;
    }
    return 0;
}
