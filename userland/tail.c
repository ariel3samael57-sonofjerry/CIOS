/* CIOS Phase BA — userspace tail (last N lines, default 10) */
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
    const char *file = 0;
    int nlines = 10;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 2 && try[0] <= 8 && try[1] > 0x1000) {
            file = (const char *)(uintptr_t)try[2];
            if ((int)try[0] > 2) {
                const char *a = (const char *)(uintptr_t)try[3];
                int v = 0;
                while (*a >= '0' && *a <= '9') { v = v * 10 + (*a - '0'); a++; }
                if (v > 0) nlines = v;
            }
            break;
        }
    }
    if (!file) { write(1, "usage: tail <file> [n]\n", 23); exit(1); }

    long fd = open_path(file);
    if (fd < 0) { write(1, "tail: cannot open\n", 18); exit(1); }
    char buf[512];
    long n = read_fd((int)fd, buf, 511);
    close_fd((int)fd);
    if (n < 0) n = 0;
    buf[n] = 0;

    /* count total lines */
    int total = 0;
    char *p = buf;
    while (*p) {
        if (*p == '\n') total++;
        p++;
    }
    if (n > 0 && buf[n-1] != '\n') total++;

    int skip = total - nlines;
    if (skip < 0) skip = 0;
    int seen = 0;
    p = buf;
    while (*p) {
        char *s = p;
        while (*p && *p != '\n') p++;
        if (seen >= skip) {
            write(1, s, p - s);
            write(1, "\n", 1);
        }
        seen++;
        if (*p == '\n') p++;
    }
    exit(0);
}
