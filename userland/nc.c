/* CIOS Phase AG — userspace nc with poll + timeout */
#include "libc.h"

#define SYS_SOCKET     32
#define SYS_CONNECT    33
#define SYS_SOCKCLOSE  36
#define SYS_POLL       37

#define AF_INET     2
#define SOCK_STREAM 1
#define POLLIN      1
#define POLLOUT     2

struct pollfd {
    int fd;
    short events;
    short revents;
};

static long sock_socket(int domain, int type) {
    return syscall3(SYS_SOCKET, domain, type, 0);
}
static long sock_connect(int fd, uint32_t ip, uint16_t port) {
    return syscall3(SYS_CONNECT, fd, (long)ip, port);
}
static long sock_close(int fd) {
    return syscall3(SYS_SOCKCLOSE, fd, 0, 0);
}
static long poll(struct pollfd *fds, int nfds, int timeout) {
    return syscall3(SYS_POLL, (long)fds, nfds, timeout);
}

static int parse_ip(const char *s, uint32_t *out) {
    uint32_t a=0,b=0,c=0,d=0; int dots=0; uint32_t cur=0;
    while (*s) {
        if (*s >= '0' && *s <= '9') { cur = cur * 10 + (uint32_t)(*s - '0'); }
        else if (*s == '.') {
            if (dots==0) a=cur; else if (dots==1) b=cur; else if (dots==2) c=cur;
            cur=0; dots++;
        } else break;
        s++;
    }
    if (dots != 3) return -1;
    d = cur;
    *out = (a << 24) | (b << 16) | (c << 8) | d;
    return 0;
}

static void print_ip(uint32_t ip) {
    char buf[32];
    int i = 0;
    for (int o = 3; o >= 0; o--) {
        uint32_t v = (ip >> (o * 8)) & 0xff;
        if (v >= 100) buf[i++] = '0' + (v / 100);
        if (v >= 10)  buf[i++] = '0' + ((v / 10) % 10);
        buf[i++] = '0' + (v % 10);
        if (o) buf[i++] = '.';
    }
    buf[i] = 0;
    write(1, buf, i);
}

void _start(void) {
    uint64_t rsp;
    __asm__ volatile ("mov %%rsp, %0" : "=r"(rsp));
    uint64_t *vec = (uint64_t *)(uintptr_t)rsp;
    int argc = 1;
    const char *argv1 = 0, *argv2 = 0, *argv3 = 0;
    for (int off = 0; off < 16; off++) {
        uint64_t *try = (uint64_t *)(uintptr_t)(rsp + off * 8);
        if (try[0] >= 1 && try[0] <= 8 && try[1] > 0x1000) {
            argc = (int)try[0];
            if (argc > 1) argv1 = (const char *)(uintptr_t)try[2];
            if (argc > 2) argv2 = (const char *)(uintptr_t)try[3];
            if (argc > 3) argv3 = (const char *)(uintptr_t)try[4];
            break;
        }
    }

    uint32_t ip = 0x0a000202;
    uint16_t port = 80;
    const char *msg = "GET / HTTP/1.0\r\nHost: cios\r\n\r\n";
    if (argv1 && parse_ip(argv1, &ip) < 0) { write(1, "nc: bad IP\n", 12); exit(1); }
    if (argv2) {
        port = 0;
        const char *p = argv2;
        while (*p >= '0' && *p <= '9') { port = (uint16_t)(port * 10 + (*p - '0')); p++; }
        if (!port) port = 80;
    }
    if (argv3) msg = argv3;

    write(1, "nc: Phase AG ", 14);
    print_ip(ip);
    write(1, ":", 1);
    char pbuf[8]; int pi = 0; uint16_t pp = port;
    if (pp == 0) pbuf[pi++] = '0';
    else { char tmp[8]; int ti = 0; while (pp) { tmp[ti++] = '0' + (pp % 10); pp /= 10; } while (ti) pbuf[pi++] = tmp[--ti]; }
    pbuf[pi] = 0;
    write(1, pbuf, pi);
    write(1, " (poll)\n", 8);

    long s = sock_socket(AF_INET, SOCK_STREAM);
    if (s < 0) { write(1, "socket failed\n", 14); exit(1); }
    if (sock_connect((int)s, ip, port) < 0) {
        write(1, "connect failed\n", 15);
        sock_close((int)s);
        exit(1);
    }
    int mlen = 0; while (msg[mlen]) mlen++;
    write((int)s, msg, mlen);

    /* Phase AG: poll for readability with 2-second timeout (~200 ticks) */
    struct pollfd pfd;
    pfd.fd = (int)s;
    pfd.events = POLLIN;
    pfd.revents = 0;
    long pr = poll(&pfd, 1, 200);
    if (pr > 0 && (pfd.revents & POLLIN)) {
        char buf[256];
        long n = read((int)s, buf, 255);
        if (n > 0) {
            write(1, "rx: ", 4);
            write(1, buf, n);
            write(1, "\n", 1);
        }
    } else {
        write(1, "poll: timeout or no data\n", 25);
    }
    close((int)s);
    write(1, "nc: done\n", 9);
    exit(0);
}
