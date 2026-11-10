/* CIOS Phase AT — userspace touch (create empty file) */
#include "libc.h"

#define SYS_WRITE_PATH 48

static long write_path(const char *p, const char *b, long n) {
    return syscall3(SYS_WRITE_PATH, (long)p, (long)b, n);
}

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
    if (!arg || !*arg) { write(1, "usage: touch <file>\n", 20); exit(1); }
    if (write_path(arg, "", 0) < 0) { write(1, "touch: failed\n", 14); exit(1); }
    write(1, "touch: created\n", 15);
    exit(0);
}
