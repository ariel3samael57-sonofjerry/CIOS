/* CIOS Phase AS — userspace cat (uses process cwd) */
#include "libc.h"

#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8

static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    const char *arg = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 1 && try[0] <= 8 && try[1] > 0x1000) {
            if ((int)try[0] > 1) arg = (const char *)(uintptr_t)try[2];
            break;
        }
    }
    if (!arg || !*arg) {
        write(1, "usage: cat <file>\n", 18);
        exit(1);
    }
    long fd = open_path(arg);
    if (fd < 0) {
        write(1, "cat: cannot open\n", 18);
        exit(1);
    }
    char buf[512];
    for (;;) {
        long n = read_fd((int)fd, buf, 511);
        if (n <= 0) break;
        write(1, buf, n);
    }
    close_fd((int)fd);
    exit(0);
}
