/* CIOS Phase AW — userspace echo (stdout or redirect to file) */
#include "libc.h"

#define SYS_WRITE_PATH 48

static long write_path(const char *p, const char *b, long n) {
    return syscall3(SYS_WRITE_PATH, (long)p, (long)b, n);
}

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    int argc = 1;
    const char *args[8];
    for (int i = 0; i < 8; i++) args[i] = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 1 && try[0] <= 8 && try[1] > 0x1000) {
            argc = (int)try[0];
            for (int i = 0; i < argc && i < 8; i++)
                args[i] = (const char *)(uintptr_t)try[1 + i];
            break;
        }
    }

    /* If last arg starts with >, write the rest to that file */
    const char *outfile = 0;
    int limit = argc;
    if (argc > 2 && args[argc - 1] && args[argc - 1][0] == '>') {
        outfile = args[argc - 1] + 1;
        limit = argc - 1;
    }

    char buf[256];
    int bi = 0;
    for (int i = 1; i < limit && bi < 250; i++) {
        if (i > 1 && bi < 250) buf[bi++] = ' ';
        const char *s = args[i];
        while (s && *s && bi < 250) buf[bi++] = *s++;
    }
    buf[bi++] = '\n';
    buf[bi] = 0;

    if (outfile && *outfile) {
        if (write_path(outfile, buf, bi) < 0)
            write(1, "echo: write failed\n", 19);
        else
            write(1, "echo: wrote\n", 12);
    } else {
        write(1, buf, bi);
    }
    exit(0);
}
