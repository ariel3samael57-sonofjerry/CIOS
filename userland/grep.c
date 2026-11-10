/* CIOS Phase AX — userspace grep */
#include "libc.h"

#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8

static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }

static int contains(const char *line, const char *pat) {
    if (!pat || !*pat) return 1;
    while (*line) {
        const char *a = line, *b = pat;
        while (*a && *b && *a == *b) { a++; b++; }
        if (!*b) return 1;
        line++;
    }
    return 0;
}

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    const char *pat = 0, *file = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 2 && try[0] <= 8 && try[1] > 0x1000) {
            pat = (const char *)(uintptr_t)try[2];
            if ((int)try[0] > 2) file = (const char *)(uintptr_t)try[3];
            break;
        }
    }
    if (!pat || !file) { write(1, "usage: grep <pat> <file>\n", 25); exit(1); }

    long fd = open_path(file);
    if (fd < 0) { write(1, "grep: cannot open\n", 18); exit(1); }
    char buf[512];
    long n = read_fd((int)fd, buf, 511);
    close_fd((int)fd);
    if (n < 0) n = 0;
    buf[n] = 0;

    /* scan lines */
    char *p = buf;
    while (*p) {
        char *start = p;
        while (*p && *p != '\n') p++;
        char saved = *p;
        *p = 0;
        if (contains(start, pat)) {
            write(1, start, p - start);
            write(1, "\n", 1);
        }
        if (saved) p++;
        else break;
    }
    exit(0);
}
