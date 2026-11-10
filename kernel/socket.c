#include "include/socket.h"
#include "include/tcp.h"
#include "include/udp.h"
#include "include/netcfg.h"
#include "include/net.h"
#include "include/kernel.h"

struct sock {
    int used;
    int type; /* SOCK_STREAM / SOCK_DGRAM */
    uint16_t port;
    uint32_t peer_ip;
    uint16_t peer_port;
    int tcp_id; /* for STREAM */
    int bound;
    int connected;
    int listening; /* Phase AI */
};

static struct sock socks[SOCKET_MAX];

void sock_init(void) {
    for (int i = 0; i < SOCKET_MAX; i++) {
        socks[i].used = 0;
        socks[i].tcp_id = -1;
    }
}

int sock_socket(int domain, int type) {
    if (domain != AF_INET) return -1;
    if (type != SOCK_STREAM && type != SOCK_DGRAM) return -1;
    for (int i = 0; i < SOCKET_MAX; i++) {
        if (socks[i].used) continue;
        socks[i].used = 1;
        socks[i].type = type;
        socks[i].port = 0;
        socks[i].peer_ip = 0;
        socks[i].peer_port = 0;
        socks[i].tcp_id = -1;
        socks[i].bound = 0;
        socks[i].connected = 0;
        socks[i].listening = 0;
        return i;
    }
    return -1;
}

int sock_bind(int fd, uint16_t port) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used) return -1;
    socks[fd].port = port;
    socks[fd].bound = 1;
    return 0;
}

int sock_listen(int fd, int backlog) {
    (void)backlog;
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used) return -1;
    if (socks[fd].type != SOCK_STREAM) return -1;
    int id = tcp_listen(socks[fd].port);
    if (id < 0) return -1;
    socks[fd].tcp_id = id;
    socks[fd].listening = 1;
    return 0;
}

int sock_accept(int fd) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used || !socks[fd].listening)
        return -1;
    int cid = tcp_accept(socks[fd].tcp_id);
    if (cid < 0) return -1;
    /* allocate a new socket that wraps the accepted TCP pcb */
    int ns = -1;
    for (int i = 0; i < SOCKET_MAX; i++)
        if (!socks[i].used) { ns = i; break; }
    if (ns < 0) return -1;
    socks[ns].used = 1;
    socks[ns].type = SOCK_STREAM;
    socks[ns].tcp_id = cid;
    socks[ns].connected = 1;
    socks[ns].listening = 0;
    return ns;
}

int sock_connect(int fd, uint32_t ip, uint16_t port) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used) return -1;
    socks[fd].peer_ip = ip;
    socks[fd].peer_port = port;
    if (socks[fd].type == SOCK_STREAM) {
        int id = tcp_connect(ip, port);
        if (id < 0) return -1;
        socks[fd].tcp_id = id;
        socks[fd].connected = 1;
        /* poll briefly for handshake */
        for (int i = 0; i < 50; i++) {
            net_poll_stack(8);
            if (tcp_state_of(id) == TCP_ESTABLISHED) break;
            for (volatile int j = 0; j < 100000; j++) {}
        }
        return tcp_state_of(id) == TCP_ESTABLISHED ? 0 : -1;
    }
    /* UDP: just record peer */
    if (!socks[fd].bound) {
        socks[fd].port = 50000 + (uint16_t)fd;
        socks[fd].bound = 1;
    }
    socks[fd].connected = 1;
    return 0;
}

int sock_send(int fd, const void *buf, int len) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used || len < 0) return -1;
    if (socks[fd].type == SOCK_STREAM) {
        return tcp_send(socks[fd].tcp_id, buf, (uint32_t)len);
    }
    if (!socks[fd].connected) return -1;
    return udp_send(socks[fd].port, socks[fd].peer_ip, socks[fd].peer_port, buf, (uint32_t)len);
}

int sock_recv(int fd, void *buf, int max) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used || max <= 0) return -1;
    if (socks[fd].type == SOCK_STREAM) {
        net_poll_stack(8);
        return tcp_recv(socks[fd].tcp_id, buf, (uint32_t)max);
    }
    uint32_t sip = 0;
    uint16_t sport = 0;
    net_poll_stack(8);
    return udp_recv(socks[fd].port, &sip, &sport, buf, (uint32_t)max);
}

int sock_close(int fd) {
    if (fd < 0 || fd >= SOCKET_MAX || !socks[fd].used) return -1;
    if (socks[fd].type == SOCK_STREAM && socks[fd].tcp_id >= 0)
        tcp_close(socks[fd].tcp_id);
    socks[fd].used = 0;
    socks[fd].tcp_id = -1;
    return 0;
}

void sock_report(void) {
    console_write("sockets:\n");
    for (int i = 0; i < SOCKET_MAX; i++) {
        if (!socks[i].used) continue;
        console_write("  fd=");
        console_write_dec((uint64_t)i);
        console_write(socks[i].type == SOCK_STREAM ? " TCP" : " UDP");
        console_write(" port=");
        console_write_dec(socks[i].port);
        console_write("\n");
    }
}
