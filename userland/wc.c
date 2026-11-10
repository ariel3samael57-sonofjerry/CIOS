/* CIOS Phase AY — userspace wc (lines, words, bytes) */
#include "libc.h"

#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8

static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }

static void print_num(long n) {
    if (n == 0) { write(1, "0", 1); return; }
    char tmp[16]; int ti = 0;
    if (n < 0) { write(1, "-", 1); n = -n; }
    while (n && ti < 15) { tmp[ti++] = '0' + (n % 10); n /= 10; }
    while (ti) { char c = tmp[--ti]; write(1, &c, 1); }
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
    if (!file) { write(1, "usage: wc <file>\n", 17); exit(1); }

    long fd = open_path(file);
    if (fd < 0) { write(1, "wc: cannot open\n", 16); exit(1); }
    char buf[512];
    long n = read_fd((int)fd, buf, 511);
    close_fd((int)fd);
    if (n < 0) n = 0;
    buf[n] = 0;

    long lines = 0, words = 0, bytes = n;
    int in_word = 0;
    for (long i = 0; i < n; i++) {
        char c = buf[i];
        if (c == '\n') lines++;
        if (c == ' ' || c == '\n' || c == '\t') {
            if (in_word) { words++; in_word = 0; }
        } else {
            in_word = 1;
        }
    }
    if (in_word) words++;

    print_num(lines); write(1, " ", 1);
    print_num(words); write(1, " ", 1);
    print_num(bytes); write(1, " ", 1);
    write(1, file, 16);
    write(1, "\n", 1);
    exit(0);
}
