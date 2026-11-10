/* CIOS Phase AV — userspace mv (copy + unlink) */
#include "libc.h"

#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8
#define SYS_UNLINK 47
#define SYS_WRITE_PATH 48

static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }
static long write_path(const char *p, const char *b, long n) {
    return syscall3(SYS_WRITE_PATH, (long)p, (long)b, n);
}
static long unlink_path(const char *p) { return syscall3(SYS_UNLINK, (long)p, 0, 0); }

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    const char *src = 0, *dst = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 2 && try[0] <= 8 && try[1] > 0x1000) {
            src = (const char *)(uintptr_t)try[2];
            if ((int)try[0] > 2) dst = (const char *)(uintptr_t)try[3];
            break;
        }
    }
    if (!src || !dst) { write(1, "usage: mv <src> <dst>\n", 22); exit(1); }

    long fd = open_path(src);
    if (fd < 0) { write(1, "mv: cannot open src\n", 20); exit(1); }
    char buf[512];
    long n = read_fd((int)fd, buf, 511);
    close_fd((int)fd);
    if (n < 0) n = 0;
    if (write_path(dst, buf, n) < 0) { write(1, "mv: write failed\n", 17); exit(1); }
    if (unlink_path(src) < 0) { write(1, "mv: unlink failed\n", 18); exit(1); }
    write(1, "mv: done\n", 9);
    exit(0);
}
