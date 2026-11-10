/* CIOS Phase AT — userspace rm */
#include "libc.h"

#define SYS_UNLINK 47

static long unlink_path(const char *p) { return syscall3(SYS_UNLINK, (long)p, 0, 0); }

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
    if (!arg || !*arg) { write(1, "usage: rm <path>\n", 17); exit(1); }
    if (unlink_path(arg) < 0) { write(1, "rm: failed\n", 11); exit(1); }
    write(1, "rm: removed\n", 12);
    exit(0);
}
