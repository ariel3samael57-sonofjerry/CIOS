#pragma once
#include <stdint.h>
#include <stddef.h>

#define FD_MAX 16
#define FD_STDIN  0
#define FD_STDOUT 1
#define FD_STDERR 2

#define FD_O_NONBLOCK  0x1

/* struct stat for sys_fstat/sys_stat (job #115). There is no
 * include/stat.h in this freestanding kernel, so the type lives here
 * with the other fd-syscall declarations. Field layout follows the
 * usual POSIX names; times are seconds since boot (see fd.c). */
struct stat {
    uint64_t st_dev;
    uint64_t st_ino;
    uint32_t st_mode;
    uint32_t st_nlink;
    uint32_t st_uid;
    uint32_t st_gid;
    uint64_t st_size;
    uint64_t st_blksize;
    uint64_t st_blocks;
    int64_t  st_atime;
    int64_t  st_mtime;
    int64_t  st_ctime;
};

#define S_IFMT   0170000
#define S_IFSOCK 0140000
#define S_IFLNK  0120000
#define S_IFREG  0100000
#define S_IFBLK  0060000
#define S_IFDIR  0040000
#define S_IFCHR  0020000
#define S_IFIFO  0010000
#define S_IRWXU  00700
#define S_IRUSR  00400
#define S_IWUSR  00200
#define S_IXUSR  00100
#define S_IRWXG  00070
#define S_IRGRP  00040
#define S_IWGRP  00020
#define S_IXGRP  00010
#define S_IRWXO  00007
#define S_IROTH  00004
#define S_IWOTH  00002
#define S_IXOTH  00001
/* fd kinds (moved here from fd.c for #112: the syscall layer must know
   whether fd_write's 0 means "wrote len bytes" or "wrote nothing"). */
enum fd_kind {
    FD_KIND_NONE = 0,
    FD_KIND_CONSOLE,
    FD_KIND_FILE,
    FD_KIND_PIPE_R,
    FD_KIND_PIPE_W,
    FD_KIND_SOCKET,  /* Phase AE */
    FD_KIND_EVENT    /* Phase AK */
};

/* Kind of an open fd, or -1 if fd is not open. */
int  fd_kind(int fd);

int  fd_open(const char *path);
int  fd_read(int fd, char *buf, int max);
int  fd_write(int fd, const char *buf, int len);
int  fd_close(int fd);
/* sys_fstat/sys_stat (job #115): 0 on success with *buf filled, -1 on error */
int  fd_fstat(int fd, struct stat *buf);
int  fd_stat(const char *path, struct stat *buf);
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

/* struct dirent for sys_getdents (job #117). There is no
 * include/dirent.h in this freestanding kernel, so the type lives here
 * with the other fd-syscall declarations. */
struct dirent {
    uint64_t d_ino;
    int64_t  d_off;
    uint16_t d_reclen;
    uint8_t  d_type;
    char     d_name[256];
};

#define DT_UNKNOWN 0
#define DT_FIFO    1
#define DT_CHR     2
#define DT_DIR     4
#define DT_BLK     6
#define DT_REG     8
#define DT_LNK     10
#define DT_SOCK    12

/* sys_getdents (job #117): read directory entries into buf, up to count
 * bytes. Returns bytes written, 0 at end of directory, -1 on error. */
int fd_getdents(int fd, char *buf, int count);

int fd_eventfd(void); /* Phase AK: pollable eventfd process fd */
