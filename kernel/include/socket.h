#pragma once
#include <stdint.h>

#define AF_INET     2
#define SOCK_STREAM 1
#define SOCK_DGRAM  2

#define SOCKET_MAX 8

int  sock_socket(int domain, int type);
int  sock_bind(int fd, uint16_t port);
int  sock_listen(int fd, int backlog);
int  sock_accept(int fd); /* returns new process fd or -1 */
int  sock_connect(int fd, uint32_t ip, uint16_t port);
int  sock_send(int fd, const void *buf, int len);
int  sock_recv(int fd, void *buf, int max);
int  sock_close(int fd);
void sock_init(void);
void sock_report(void);
