#include "libc.h"

void _exit(int code) {
    __syscall1(SYS_EXIT, code);
    for (;;) __asm__ volatile ("hlt");
}

long write(int fd, const void *buf, unsigned long len) {
    return __syscall3(SYS_WRITE, fd, (long)buf, (long)len);
}

long read(int fd, void *buf, unsigned long len) {
    return __syscall3(SYS_READ, fd, (long)buf, (long)len);
}

int open(const char *path) {
    return (int)__syscall1(SYS_OPEN, (long)path);
}

int close(int fd) {
    return (int)__syscall1(SYS_CLOSE, fd);
}

long getpid(void) {
    return __syscall1(SYS_GETPID, 0);
}

long getticks(void) {
    return __syscall1(SYS_GETTICKS, 0);
}

void *mmap(void *addr, unsigned long len, int prot, int flags, int fd, long offset) {
    return (void *)__syscall6(SYS_MMAP, (long)addr, (long)len, (long)prot, (long)flags, (long)fd, (long)offset);
}

int munmap(void *addr, unsigned long len) {
    return (int)__syscall2(SYS_MUNMAP, (long)addr, (long)len);
}

void yield(void) {
    __syscall1(SYS_YIELD, 0);
}

unsigned long strlen(const char *s) {
    unsigned long n = 0;
    while (s[n]) n++;
    return n;
}

void print(const char *s) {
    write(1, s, strlen(s));
}

void print_dec(long v) {
    char buf[24];
    int i = 0;
    int neg = 0;
    if (v < 0) { neg = 1; v = -v; }
    if (v == 0) buf[i++] = '0';
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    if (neg) buf[i++] = '-';
    /* reverse */
    for (int j = 0; j < i / 2; j++) {
        char t = buf[j]; buf[j] = buf[i - 1 - j]; buf[i - 1 - j] = t;
    }
    write(1, buf, (unsigned long)i);
}

void print_hex(unsigned long v) {
    const char *h = "0123456789abcdef";
    char buf[18];
    buf[0] = '0'; buf[1] = 'x';
    for (int i = 0; i < 16; i++)
        buf[2 + i] = h[(v >> (60 - i * 4)) & 0xf];
    write(1, buf, 18);
}
