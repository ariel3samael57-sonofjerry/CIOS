/* CIOS Phase AM — userspace filewatch: waits on eventfd, prints on damage */
#include "libc.h"

#define SYS_EVENTFD_CREATE 42
#define SYS_POLL 37
#define POLLIN 1

struct pollfd { int fd; short events; short revents; };

static long eventfd_create(void) { return syscall3(SYS_EVENTFD_CREATE, 0, 0, 0); }
static long poll(struct pollfd *fds, int n, int t) { return syscall3(SYS_POLL, (long)fds, n, t); }

void _start(void) {
    write(1, "filewatch: Phase AM eventfd watcher\n", 36);
    long efd = eventfd_create();
    if (efd < 0) { write(1, "eventfd create failed\n", 21); exit(1); }
    write(1, "filewatch: waiting for damage...\n", 33);

    for (int i = 0; i < 20; i++) {
        struct pollfd pfd;
        pfd.fd = (int)efd;
        pfd.events = POLLIN;
        pfd.revents = 0;
        long r = poll(&pfd, 1, 50);
        if (r > 0 && (pfd.revents & POLLIN)) {
            char buf[4];
            long n = read((int)efd, buf, 4);
            write(1, "filewatch: damage event\n", 24);
            if (n > 0) {
                write(1, "  count=", 8);
                /* print low byte as decimal-ish */
                char c = buf[0];
                if (c >= 0 && c < 10) {
                    char d = '0' + c;
                    write(1, &d, 1);
                }
                write(1, "\n", 1);
            }
        }
    }
    write(1, "filewatch: done\n", 16);
    exit(0);
}
