/* CIOS Phase BB — userspace sort (simple line sort) */
#include "libc.h"

#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8

static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }

static int cmp(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return (unsigned char)*a - (unsigned char)*b;
}

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    const char *file = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 2 && try[0] <= 8 && try[1] > 0x1000) {
            file = (const char *)(uintptr_t)try[2];
            break;
        }
    }
    if (!file) { write(1, "usage: sort <file>\n", 19); exit(1); }

    long fd = open_path(file);
    if (fd < 0) { write(1, "sort: cannot open\n", 18); exit(1); }
    char buf[512];
    long n = read_fd((int)fd, buf, 511);
    close_fd((int)fd);
    if (n < 0) n = 0;
    buf[n] = 0;

    /* collect up to 32 line pointers */
    char *lines[32];
    int nl = 0;
    char *p = buf;
    while (*p && nl < 32) {
        lines[nl++] = p;
        while (*p && *p != '\n') p++;
        if (*p == '\n') { *p = 0; p++; }
    }

    /* simple bubble sort */
    for (int i = 0; i < nl; i++)
        for (int j = i + 1; j < nl; j++)
            if (cmp(lines[i], lines[j]) > 0) {
                char *tmp = lines[i];
                lines[i] = lines[j];
                lines[j] = tmp;
            }

    for (int i = 0; i < nl; i++) {
        write(1, lines[i], 64);
        write(1, "\n", 1);
    }
    exit(0);
}
