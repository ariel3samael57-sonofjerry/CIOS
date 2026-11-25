/*
 * seal/tcp.c - Basic TCP socket abstraction for SEAL userland
 *
 * Paper/testnet only. No mainnet, no real wallets, no secrets.
 * Strictly for local loopback testing.
 */

#include <stdint.h>
#include <stddef.h>

/* Minimal socket API stubs for freestanding environment */
extern int sys_socket(int domain, int type, int protocol);
extern int sys_bind(int sockfd, const void *addr, int addrlen);
extern int sys_listen(int sockfd, int backlog);
extern int sys_accept(int sockfd, void *addr, int *addrlen);
extern int sys_connect(int sockfd, const void *addr, int addrlen);
extern int sys_send(int sockfd, const void *buf, size_t len, int flags);
extern int sys_recv(int sockfd, void *buf, size_t len, int flags);
extern int sys_close(int sockfd);

typedef struct {
    int fd;
    int is_server;
    int is_connected;
} seal_tcp_t;

int seal_tcp_create(seal_tcp_t *tcp, int is_server) {
    if (!tcp) return -1;
    tcp->fd = sys_socket(2, 1, 0); /* AF_INET, SOCK_STREAM, IPPROTO_TCP */
    if (tcp->fd < 0) return -1;
    tcp->is_server = is_server;
    tcp->is_connected = 0;
    return 0;
}

int seal_tcp_bind_listen(seal_tcp_t *tcp, uint16_t port) {
    if (!tcp || !tcp->is_server) return -1;
    /* Simplified bind to 127.0.0.1:port */
    struct {
        uint8_t family;
        uint16_t port;
        uint8_t addr[4];
    } __attribute__((packed)) addr = { 2, port, {127, 0, 0, 1} };
    if (sys_bind(tcp->fd, &addr, sizeof(addr)) < 0) return -1;
    if (sys_listen(tcp->fd, 5) < 0) return -1;
    return 0;
}

int seal_tcp_accept(seal_tcp_t *tcp, seal_tcp_t *client) {
    if (!tcp || !tcp->is_server || !client) return -1;
    client->fd = sys_accept(tcp->fd, NULL, NULL);
    if (client->fd < 0) return -1;
    client->is_server = 0;
    client->is_connected = 1;
    return 0;
}

int seal_tcp_connect(seal_tcp_t *tcp, uint16_t port) {
    if (!tcp || tcp->is_server) return -1;
    struct {
        uint8_t family;
        uint16_t port;
        uint8_t addr[4];
    } __attribute__((packed)) addr = { 2, port, {127, 0, 0, 1} };
    if (sys_connect(tcp->fd, &addr, sizeof(addr)) < 0) return -1;
    tcp->is_connected = 1;
    return 0;
}

int seal_tcp_send(seal_tcp_t *tcp, const void *buf, size_t len) {
    if (!tcp || !tcp->is_connected) return -1;
    return sys_send(tcp->fd, buf, len, 0);
}

int seal_tcp_recv(seal_tcp_t *tcp, void *buf, size_t len) {
    if (!tcp || !tcp->is_connected) return -1;
    return sys_recv(tcp->fd, buf, len, 0);
}

void seal_tcp_close(seal_tcp_t *tcp) {
    if (tcp && tcp->fd >= 0) {
        sys_close(tcp->fd);
        tcp->fd = -1;
        tcp->is_connected = 0;
    }
}
