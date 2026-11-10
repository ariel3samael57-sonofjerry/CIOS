/* CIOS Phase AP — userspace cd */
#include "libc.h"

#define SYS_CHDIR  44
#define SYS_GETCWD 45

static long chdir_path(const char *p) { return syscall3(SYS_CHDIR, (long)p, 0, 0); }
static long getcwd(char *b, long n) { return syscall3(SYS_GETCWD, (long)b, n, 0); }

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    const char *arg = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 1 && try[0] <= 8 && try[1] > 0x1000) {
            if ((int)try[0] > 1)
                arg = (const char *)(uintptr_t)try[2];
            break;
        }
    }

    if (!arg || !*arg) {
        char cwd[128];
        long n = getcwd(cwd, 127);
        write(1, "cwd: ", 5);
        if (n > 0) write(1, cwd, n);
        write(1, "\n", 1);
        exit(0);
    }

    if (chdir_path(arg) < 0) {
        write(1, "cd: failed\n", 11);
        exit(1);
    }
    char cwd[128];
    long n = getcwd(cwd, 127);
    write(1, "cd: ", 4);
    if (n > 0) write(1, cwd, n);
    write(1, "\n", 1);
    exit(0);
}
