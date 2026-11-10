/* CIOS Phase AI — multi-socket echo server using poll/select_read */
#include "libc.h"

#define SYS_SOCKET     32
#define SYS_LISTEN     38
#define SYS_ACCEPT     39
#define SYS_SOCKCLOSE  36
#define SYS_POLL       37
#define AF_INET     2
#define SOCK_STREAM 1
#define POLLIN      1
struct pollfd { int fd; short events; short revents; };

static long sock_socket(int d, int t) { return syscall3(SYS_SOCKET, d, t, 0); }
static long sock_listen(int fd, int b) { return syscall3(SYS_LISTEN, fd, b, 0); }
static long sock_accept(int fd) { return syscall3(SYS_ACCEPT, fd, 0, 0); }
static long sock_close(int fd) { return syscall3(SYS_SOCKCLOSE, fd, 0, 0); }

void _start(void) {
    write(1, "echod: Phase AI multi-socket echo\n", 34);

    long listen_fd = sock_socket(AF_INET, SOCK_STREAM);
    if (listen_fd < 0) { write(1, "socket fail\n", 12); exit(1); }

    /* bind is implicit via listen on the socket's port; set port 7 */
    /* For Phase AI we rely on the kernel default or a prior bind.
       Simple: listen on port 7 (echo). */
    if (sock_listen((int)listen_fd, 4) < 0) {
        write(1, "listen fail (port?)\n", 20);
        /* still try */
    }
    write(1, "echod: listening (port 7)\n", 26);

    int clients[4];
    int ncli = 0;

    for (int round = 0; round < 30; round++) {
        /* poll listen + any clients */
        struct pollfd pf[5];
        pf[0].fd = (int)listen_fd;
        pf[0].events = POLLIN;
        pf[0].revents = 0;
        for (int i = 0; i < ncli; i++) {
            pf[1+i].fd = clients[i];
            pf[1+i].events = POLLIN;
            pf[1+i].revents = 0;
        }
        long r = syscall3(SYS_POLL, (long)pf, 1 + ncli, 50);
        if (r <= 0) continue;

        /* accept new */
        if (pf[0].revents & POLLIN) {
            long c = sock_accept((int)listen_fd);
            if (c >= 0 && ncli < 4) {
                clients[ncli++] = (int)c;
                write(1, "echod: accepted\n", 16);
            }
        }
        /* echo from clients */
        for (int i = 0; i < ncli; i++) {
            if (pf[1+i].revents & POLLIN) {
                char buf[128];
                long n = read(clients[i], buf, 127);
                if (n > 0) {
                    write(clients[i], buf, n);
                    write(1, "echod: echoed\n", 14);
                } else if (n == 0) {
                    close(clients[i]);
                    clients[i] = clients[--ncli];
                    i--;
                }
            }
        }
    }
    write(1, "echod: done\n", 12);
    exit(0);
}
