#include <stddef.h>

void *skynet_mmap(void *addr, size_t len, int prot, int flags, int fd, long offset) {
    (void)addr; (void)len; (void)prot; (void)flags; (void)fd; (void)offset;
    return (void*)-1;
}

int skynet_munmap(void *addr, size_t len) {
    (void)addr; (void)len;
    return -1;
}
