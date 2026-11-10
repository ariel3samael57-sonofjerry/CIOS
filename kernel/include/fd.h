#pragma once
#include <stdint.h>

#define FD_MAX 16
#define FD_STDIN  0
#define FD_STDOUT 1
#define FD_STDERR 2

#define FD_O_NONBLOCK  0x1

int  fd_open(const char *path);
int  fd_read(int fd, char *buf, int max);
int  fd_write(int fd, const char *buf, int len);
int  fd_close(int fd);
void fd_init(void);
int  fd_pipe(int *rfd, int *wfd);
/* Phase AE: sockets as process fds */
int  fd_socket(int domain, int type); /* returns process fd or -1 */
int  fd_sock_connect(int fd, uint32_t ip, uint16_t port);
int  fd_sock_send(int fd, const void *buf, int len);
int  fd_sock_recv(int fd, void *buf, int max);
int  fd_sock_close(int fd);
int  fd_sock_listen(int fd, int backlog);
int  fd_sock_accept(int fd); /* returns new process fd */

/* Q2 */
int  fd_set_flags(int fd, int flags);
int  fd_get_flags(int fd);
/* poll one fd: returns 1 if readable, 2 if writable, 3 both, 0 none, -1 error */
int  fd_poll(int fd, int want_read, int want_write);
/* Q5: copy parent fd table into child (fork) */
void fd_clone_from(int parent_pid, int child_pid);



/* Phase AG: poll */
#define POLLIN   1
#define POLLOUT  2
#define POLLERR  4

struct pollfd {
    int fd;
    short events;
    short revents;
};

int fd_poll_multi(struct pollfd *fds, int nfds, int timeout_ticks);

int fd_eventfd(void); /* Phase AK: pollable eventfd process fd */
