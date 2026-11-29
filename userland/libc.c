#include "libc.h"

/*
 * Userland libc implementation.
 *
 * The syscall wrappers (write/read/open/close/getpid/getticks/yield/...)
 * live as static inlines in libc.h; this file only holds what libc.h
 * does not provide: process exit, getpid, and the print helpers.
 * (M5 #156: this file used __syscall1/__syscall3, which libc.h never
 * defined, and redefined the libc.h inlines — so no userland program
 * could be built. Fixed to use libc.h syscall3().)
 */

void _exit(int code) {
    syscall3(SYS_EXIT, code, 0, 0);
    for (;;) __asm__ volatile ("hlt");
}

long getpid(void) {
    return syscall3(SYS_GETPID, 0, 0, 0);
}

unsigned long strlen(const char *s) {
    unsigned long n = 0;
    while (s[n]) n++;
    return n;
}

void print(const char *s) {
    write(1, s, (long)strlen(s));
}

void print_dec(long v) {
    char buf[24];
    int i = 0;
    int neg = 0;
    if (v < 0) { neg = 1; v = -v; }
    if (v == 0) buf[i++] = 48;
    while (v) { buf[i++] = (char)(48 + (v % 10)); v /= 10; }
    if (neg) buf[i++] = 45;
    /* reverse */
    for (int j = 0; j < i / 2; j++) {
        char t = buf[j]; buf[j] = buf[i - 1 - j]; buf[i - 1 - j] = t;
    }
    write(1, buf, (long)i);
}

void print_hex(unsigned long v) {
    const char *h = "0123456789abcdef";
    char buf[18];
    buf[0] = 48; buf[1] = 120;
    for (int i = 0; i < 16; i++)
        buf[2 + i] = h[(v >> (60 - i * 4)) & 0xf];
    write(1, buf, 18);
}
