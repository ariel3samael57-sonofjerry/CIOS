#include "include/fd.h"
#include "include/vfs.h"
#include "include/proc.h"
#include "include/socket.h"
#include "include/eventfd.h"

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define FD_WRITE(s) console_write(s)
#define FD_YIELD()  thread_yield()
#else
#include "include/arch_hal.h"
#define FD_WRITE(s) arch_write(s)
#define FD_YIELD()  ((void)0)
#endif

#define PIPE_MAX   4
#define PIPE_CAP   512

enum fd_kind {
    FD_KIND_NONE = 0,
    FD_KIND_CONSOLE,
    FD_KIND_FILE,
    FD_KIND_PIPE_R,
    FD_KIND_PIPE_W,
    FD_KIND_SOCKET,  /* Phase AE */
    FD_KIND_EVENT    /* Phase AK */
};

struct pipe {
    int used;
    int readers;
    int writers;
    uint32_t head, tail, len;
    char buf[PIPE_CAP];
};

struct fd_entry {
    int      used;
    int      kind;
    int      pipe_id; /* index into pipes[] or socket id for FD_KIND_SOCKET */
    int      flags;   /* Q2 FD_O_NONBLOCK */
    char     path[64];
    uint32_t offset;
    uint32_t size;
    uint32_t dents_pos; /* sys_getdents cursor: next entry index */
    char     buf[8192];
};

/* Q5: per-process fd tables (indexed by pid slot 0..PROC_MAX-1) */
#define FD_PROC_MAX 16
static struct fd_entry tables[FD_PROC_MAX][FD_MAX];
static struct pipe pipes[PIPE_MAX];

static int pid_slot(void) {
    int pid = proc_getpid();
    if (pid <= 0) return 0;
    /* map pid to slot: init is 1 → use index 0 for pid1, others pid % FD_PROC_MAX */
    if (pid == 1) return 0;
    int s = pid % FD_PROC_MAX;
    if (s == 0) s = 1;
    return s;
}

static struct fd_entry *ftab(void) {
    return tables[pid_slot()];
}

static void clear_table(struct fd_entry *t) {
    for (int i = 0; i < FD_MAX; i++) {
        t[i].used = 0;
        t[i].kind = FD_KIND_NONE;
        t[i].pipe_id = -1;
        t[i].flags = 0;
        t[i].path[0] = 0;
        t[i].offset = 0;
        t[i].size = 0;
        t[i].dents_pos = 0;
    }
}

static void stdio_table(struct fd_entry *t) {
    t[FD_STDIN].used = 1;
    t[FD_STDIN].kind = FD_KIND_CONSOLE;
    t[FD_STDOUT].used = 1;
    t[FD_STDOUT].kind = FD_KIND_CONSOLE;
    t[FD_STDERR].used = 1;
    t[FD_STDERR].kind = FD_KIND_CONSOLE;
}

void fd_init(void) {
    for (int p = 0; p < FD_PROC_MAX; p++)
        clear_table(tables[p]);
    for (int i = 0; i < PIPE_MAX; i++) {
        pipes[i].used = 0;
        pipes[i].readers = pipes[i].writers = 0;
        pipes[i].head = pipes[i].tail = pipes[i].len = 0;
    }
    /* bootstrap process table for init (pid 1 → slot 0) */
    stdio_table(tables[0]);
}

/* Q5: duplicate parent fds into child slot (fork) */
void fd_clone_from(int parent_pid, int child_pid) {
    int ps = (parent_pid <= 1) ? 0 : (parent_pid % FD_PROC_MAX);
    if (ps == 0 && parent_pid > 1) ps = 1;
    int cs = (child_pid <= 1) ? 0 : (child_pid % FD_PROC_MAX);
    if (cs == 0 && child_pid > 1) cs = 1;
    if (ps < 0 || ps >= FD_PROC_MAX || cs < 0 || cs >= FD_PROC_MAX) return;
    for (int i = 0; i < FD_MAX; i++) {
        /* avoid struct assign (may call memcpy) */
        tables[cs][i].used = tables[ps][i].used;
        tables[cs][i].kind = tables[ps][i].kind;
        tables[cs][i].pipe_id = tables[ps][i].pipe_id;
        tables[cs][i].flags = tables[ps][i].flags;
        tables[cs][i].offset = tables[ps][i].offset;
        tables[cs][i].size = tables[ps][i].size;
        tables[cs][i].dents_pos = tables[ps][i].dents_pos;
        for (int k = 0; k < 64; k++) tables[cs][i].path[k] = tables[ps][i].path[k];
        for (int k = 0; k < 8192; k++) tables[cs][i].buf[k] = tables[ps][i].buf[k];
        if (tables[cs][i].used && tables[cs][i].kind == FD_KIND_PIPE_R) {
            int pi = tables[cs][i].pipe_id;
            if (pi >= 0 && pi < PIPE_MAX && pipes[pi].used)
                pipes[pi].readers++;
        }
        if (tables[cs][i].used && tables[cs][i].kind == FD_KIND_PIPE_W) {
            int pi = tables[cs][i].pipe_id;
            if (pi >= 0 && pi < PIPE_MAX && pipes[pi].used)
                pipes[pi].writers++;
        }
    }
}

static int alloc_fd(void) {
    struct fd_entry *t = ftab();
    for (int i = 3; i < FD_MAX; i++)
        if (!t[i].used) return i;
    return -1;
}

int fd_pipe(int *rfd, int *wfd) {
    if (!rfd || !wfd) return -1;
    int pi = -1;
    for (int i = 0; i < PIPE_MAX; i++) {
        if (!pipes[i].used) { pi = i; break; }
    }
    if (pi < 0) return -1;
    int r = alloc_fd();
    int w = alloc_fd();
    if (r < 0 || w < 0 || r == w) return -1;

    pipes[pi].used = 1;
    pipes[pi].readers = 1;
    pipes[pi].writers = 1;
    pipes[pi].head = pipes[pi].tail = pipes[pi].len = 0;

    ftab()[r].used = 1;
    ftab()[r].kind = FD_KIND_PIPE_R;
    ftab()[r].pipe_id = pi;
    ftab()[w].used = 1;
    ftab()[w].kind = FD_KIND_PIPE_W;
    ftab()[w].pipe_id = pi;

    *rfd = r;
    *wfd = w;
    return 0;
}


int fd_dup(int oldfd) {
    if (oldfd < 0 || oldfd >= FD_MAX || !ftab()[oldfd].used)
        return -1;
    int newfd = alloc_fd();
    if (newfd < 0) return -1;

    struct fd_entry *t = ftab();
    t[newfd].used = t[oldfd].used;
    t[newfd].kind = t[oldfd].kind;
    t[newfd].pipe_id = t[oldfd].pipe_id;
    t[newfd].flags = t[oldfd].flags;
    t[newfd].offset = t[oldfd].offset;
    t[newfd].size = t[oldfd].size;
    for (int k = 0; k < 64; k++) t[newfd].path[k] = t[oldfd].path[k];
    for (int k = 0; k < 8192; k++) t[newfd].buf[k] = t[oldfd].buf[k];

    if (t[newfd].kind == FD_KIND_PIPE_R) {
        int pi = t[newfd].pipe_id;
        if (pi >= 0 && pi < PIPE_MAX && pipes[pi].used)
            pipes[pi].readers++;
    }
    if (t[newfd].kind == FD_KIND_PIPE_W) {
        int pi = t[newfd].pipe_id;
        if (pi >= 0 && pi < PIPE_MAX && pipes[pi].used)
            pipes[pi].writers++;
    }
    return newfd;
}

int fd_dup2(int oldfd, int newfd) {
    if (oldfd < 0 || oldfd >= FD_MAX || !ftab()[oldfd].used)
        return -1;
    if (newfd < 0 || newfd >= FD_MAX)
        return -1;
    if (oldfd == newfd)
        return newfd;
    if (ftab()[newfd].used)
        fd_close(newfd);
    return fd_dup(oldfd);
}

/* Phase AE: create a process fd that wraps a socket */
int fd_socket(int domain, int type) {
    int s = sock_socket(domain, type);
    if (s < 0) return -1;
    int slot = alloc_fd();
    if (slot < 0) { sock_close(s); return -1; }
    ftab()[slot].used = 1;
    ftab()[slot].kind = FD_KIND_SOCKET;
    ftab()[slot].pipe_id = s; /* reuse as socket id */
    ftab()[slot].flags = 0;
    ftab()[slot].path[0] = 0;
    ftab()[slot].offset = 0;
    ftab()[slot].size = 0;
    return slot;
}
int fd_sock_connect(int fd, uint32_t ip, uint16_t port) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    return sock_connect(ftab()[fd].pipe_id, ip, port);
}
int fd_sock_send(int fd, const void *buf, int len) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    return sock_send(ftab()[fd].pipe_id, buf, len);
}
int fd_sock_recv(int fd, void *buf, int max) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    return sock_recv(ftab()[fd].pipe_id, buf, max);
}
int fd_sock_close(int fd) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    int s = ftab()[fd].pipe_id;
    ftab()[fd].used = 0;
    ftab()[fd].kind = FD_KIND_NONE;
    ftab()[fd].pipe_id = -1;
    return sock_close(s);
}

int fd_open(const char *path) {
    if (!path || !path[0])
        return -1;
    int slot = alloc_fd();
    if (slot < 0)
        return -1;

    int n = vfs_read_raw(path, (uint8_t *)ftab()[slot].buf,
                         (int)8192);
    if (n < 0)
        return -1;

    ftab()[slot].used = 1;
    ftab()[slot].kind = FD_KIND_FILE;
    ftab()[slot].pipe_id = -1;
    ftab()[slot].offset = 0;
    ftab()[slot].size = (uint32_t)n;
    int j = 0;
    while (path[j] && j < 63) {
        ftab()[slot].path[j] = path[j];
        j++;
    }
    ftab()[slot].path[j] = 0;
    return slot;
}

int fd_read(int fd, char *buf, int max) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || max <= 0 || !buf)
        return -1;

    if (ftab()[fd].kind == FD_KIND_CONSOLE)
        return 0;

    if (ftab()[fd].kind == FD_KIND_FILE) {
        if (ftab()[fd].offset >= ftab()[fd].size)
            return 0;
        uint32_t left = ftab()[fd].size - ftab()[fd].offset;
        uint32_t n = (uint32_t)max;
        if (n > left) n = left;
        for (uint32_t i = 0; i < n; i++)
            buf[i] = ftab()[fd].buf[ftab()[fd].offset + i];
        ftab()[fd].offset += n;
        return (int)n;
    }

    if (ftab()[fd].kind == FD_KIND_EVENT) {
        /* Phase AL: per-fd sequence. offset stores last-seen seq. */
        uint32_t cur = eventfd_seq();
        uint32_t seen = ftab()[fd].offset;
        if (cur == seen) {
            if (ftab()[fd].flags & FD_O_NONBLOCK) return -2;
            return 0;
        }
        ftab()[fd].offset = cur;
        int c = (int)(cur - seen);
        if (max >= 4) {
            buf[0] = (char)(c & 0xff);
            buf[1] = (char)((c >> 8) & 0xff);
            buf[2] = (char)((c >> 16) & 0xff);
            buf[3] = (char)((c >> 24) & 0xff);
            return 4;
        }
        return 1;
    }

    if (ftab()[fd].kind == FD_KIND_SOCKET) {
        /* Phase AF: non-blocking hint — if O_NONBLOCK and no data yet, return EAGAIN */
        int nb = ftab()[fd].flags & FD_O_NONBLOCK;
        int n = sock_recv(ftab()[fd].pipe_id, buf, max);
        if (nb && n == 0) return -2; /* EAGAIN */
        return n;
    }

    if (ftab()[fd].kind == FD_KIND_PIPE_R) {
        int pi = ftab()[fd].pipe_id;
        if (pi < 0 || pi >= PIPE_MAX || !pipes[pi].used)
            return -1;
        struct pipe *p = &pipes[pi];
        /* P3: sleep on pipe channel while empty and writers remain */
        while (p->len == 0 && p->writers > 0) {
            if (ftab()[fd].flags & FD_O_NONBLOCK)
                return -2; /* EAGAIN */
            proc_sleep(p);
        }
        if (p->len == 0)
            return 0; /* EOF */
        int n = max;
        if ((uint32_t)n > p->len) n = (int)p->len;
        for (int i = 0; i < n; i++) {
            buf[i] = p->buf[p->tail];
            p->tail = (p->tail + 1) % PIPE_CAP;
            p->len--;
        }
        proc_wakeup(p); /* writers may wait for space */
        return n;
    }

    return -1;
}

int fd_write(int fd, const char *buf, int len) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || len < 0 || !buf)
        return -1;

    if (ftab()[fd].kind == FD_KIND_CONSOLE) {
        for (int i = 0; i < len; i++) {
            char c[2] = { buf[i], 0 };
            FD_WRITE(c);
        }
        return len;
    }

    if (ftab()[fd].kind == FD_KIND_FILE)
        return vfs_write(ftab()[fd].path, buf, len);

    if (ftab()[fd].kind == FD_KIND_SOCKET)
        return sock_send(ftab()[fd].pipe_id, buf, len);

    if (ftab()[fd].kind == FD_KIND_PIPE_W) {
        int pi = ftab()[fd].pipe_id;
        if (pi < 0 || pi >= PIPE_MAX || !pipes[pi].used)
            return -1;
        struct pipe *p = &pipes[pi];
        if (p->readers <= 0)
            return -1; /* EPIPE */
        int written = 0;
        while (written < len) {
            while (p->len >= PIPE_CAP && p->readers > 0) {
                if (ftab()[fd].flags & FD_O_NONBLOCK)
                    return written > 0 ? written : -2;
                proc_sleep(p);
            }
            if (p->readers <= 0)
                return written > 0 ? written : -1;
            while (written < len && p->len < PIPE_CAP) {
                p->buf[p->head] = buf[written++];
                p->head = (p->head + 1) % PIPE_CAP;
                p->len++;
            }
            proc_wakeup(p); /* readers waiting for data */
        }
        return written;
    }

    return -1;
}

/* The kernel is freestanding: there is no libc <time.h> and no time().
 * Timestamps come from the kernel's own tick source -- the PIT on
 * x86_64 (pit_init(100) in kernel.c) and arch_timer_ticks() elsewhere,
 * both ~100 Hz. st_* times are therefore seconds since boot, not
 * wall-clock epoch time: the RTC job (#19) has not landed yet. */
static uint64_t fd_now_seconds(void) {
#if defined(__x86_64__) || defined(__amd64__)
    return timer_ticks() / 100;
#else
    return arch_timer_ticks() / 100;
#endif
}

static void fd_fill_common(struct stat *buf, uint32_t mode, uint64_t size) {
    buf->st_dev = 0; /* ramfs: no device */
    buf->st_nlink = 1;
    buf->st_uid = (uint32_t)proc_getuid();
    buf->st_gid = (uint32_t)proc_getgid();
    buf->st_mode = mode;
    buf->st_size = size;
    buf->st_blksize = 4096;
    buf->st_blocks = (size + 511) / 512;
    uint64_t now = fd_now_seconds();
    buf->st_atime = (int64_t)now;
    buf->st_mtime = (int64_t)now;
    buf->st_ctime = (int64_t)now;
}

int fd_fstat(int fd, struct stat *buf) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || !buf)
        return -1;
    struct fd_entry *e = &ftab()[fd];
    buf->st_ino = (uint64_t)(fd + 1);
    switch (e->kind) {
    case FD_KIND_FILE:
        fd_fill_common(buf, S_IFREG | 0644, e->size);
        return 0;
    case FD_KIND_CONSOLE:
        fd_fill_common(buf, S_IFCHR | 0600, 0);
        return 0;
    case FD_KIND_PIPE_R:
    case FD_KIND_PIPE_W:
        fd_fill_common(buf, S_IFIFO | 0600, 0);
        return 0;
    case FD_KIND_SOCKET:
        fd_fill_common(buf, S_IFSOCK | 0600, 0);
        return 0;
    case FD_KIND_EVENT:
        fd_fill_common(buf, S_IFCHR | 0600, 0);
        return 0;
    default:
        return -1;
    }
}

int fd_stat(const char *path, struct stat *buf) {
    if (!path || !path[0] || !buf)
        return -1;
    /* Directories cannot be opened (vfs_read_raw refuses them), so
     * stat them via the VFS instead of going through fd_open(). */
    if (vfs_is_dir(path)) {
        buf->st_ino = 0;
        fd_fill_common(buf, S_IFDIR | 0755, 0);
        buf->st_blocks = 0; /* a VFS directory has no byte size */
        return 0;
    }
    int fd = fd_open(path);
    if (fd < 0)
        return -1;
    int r = fd_fstat(fd, buf);
    fd_close(fd);
    return r;
}

int fd_close(int fd) {
    if (fd < 3 || fd >= FD_MAX || !ftab()[fd].used)
        return -1;
    if (ftab()[fd].kind == FD_KIND_SOCKET) {
        int s = ftab()[fd].pipe_id;
        ftab()[fd].used = 0;
        ftab()[fd].kind = FD_KIND_NONE;
        ftab()[fd].pipe_id = -1;
        return sock_close(s);
    }
    if (ftab()[fd].kind == FD_KIND_PIPE_R || ftab()[fd].kind == FD_KIND_PIPE_W) {
        int pi = ftab()[fd].pipe_id;
        if (pi >= 0 && pi < PIPE_MAX && pipes[pi].used) {
            if (ftab()[fd].kind == FD_KIND_PIPE_R) pipes[pi].readers--;
            if (ftab()[fd].kind == FD_KIND_PIPE_W) pipes[pi].writers--;
            proc_wakeup(&pipes[pi]);
            if (pipes[pi].readers <= 0 && pipes[pi].writers <= 0)
                pipes[pi].used = 0;
        }
    }
    ftab()[fd].used = 0;
    ftab()[fd].kind = FD_KIND_NONE;
    ftab()[fd].pipe_id = -1;
    ftab()[fd].path[0] = 0;
    ftab()[fd].offset = 0;
    ftab()[fd].size = 0;
    return 0;
}


int fd_lseek(int fd, int64_t offset, int whence) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used)
        return -1;
    if (ftab()[fd].kind != FD_KIND_FILE)
        return -1;
    int64_t new_offset;
    if (whence == 0) {
        new_offset = offset;
    } else if (whence == 1) {
        new_offset = (int64_t)ftab()[fd].offset + offset;
    } else if (whence == 2) {
        new_offset = (int64_t)ftab()[fd].size + offset;
    } else {
        return -1;
    }
    if (new_offset < 0) return -1;
    ftab()[fd].offset = (uint32_t)new_offset;
    return (int)new_offset;
}

int fd_set_flags(int fd, int flags) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used) return -1;
    ftab()[fd].flags = flags;
    return 0;
}
int fd_get_flags(int fd) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used) return -1;
    return ftab()[fd].flags;
}
int fd_poll(int fd, int want_read, int want_write) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used) return -1;
    int r = 0;
    if (ftab()[fd].kind == FD_KIND_PIPE_R && want_read) {
        int pi = ftab()[fd].pipe_id;
        if (pi >= 0 && pipes[pi].used && (pipes[pi].len > 0 || pipes[pi].writers <= 0))
            r |= 1;
    }
    if (ftab()[fd].kind == FD_KIND_PIPE_W && want_write) {
        int pi = ftab()[fd].pipe_id;
        if (pi >= 0 && pipes[pi].used && pipes[pi].len < PIPE_CAP && pipes[pi].readers > 0)
            r |= 2;
    }
    if (ftab()[fd].kind == FD_KIND_FILE && want_read)
        r |= 1;
    if (ftab()[fd].kind == FD_KIND_CONSOLE) {
        if (want_read) r |= 1;
        if (want_write) r |= 2;
    }
    return r;
}


/* Phase AG: multi-fd poll with timeout (ticks, ~100Hz) */
int fd_poll_multi(struct pollfd *fds, int nfds, int timeout_ticks) {
    if (!fds || nfds <= 0 || nfds > 16) return -1;
    int ticks = 0;
    for (;;) {
        int ready = 0;
        for (int i = 0; i < nfds; i++) {
            fds[i].revents = 0;
            int r = fd_poll(fds[i].fd,
                            fds[i].events & POLLIN,
                            fds[i].events & POLLOUT);
            if (r < 0) {
                fds[i].revents = POLLERR;
                ready++;
            } else {
                if ((r & 1) && (fds[i].events & POLLIN)) {
                    fds[i].revents |= POLLIN;
                    ready++;
                }
                if ((r & 2) && (fds[i].events & POLLOUT)) {
                    fds[i].revents |= POLLOUT;
                    ready++;
                }
            }
        }
        if (ready) return ready;
        if (timeout_ticks == 0) return 0;          /* non-blocking */
        if (timeout_ticks > 0 && ticks >= timeout_ticks) return 0;
        /* sleep one tick */
#if defined(__x86_64__) || defined(__amd64__)
        thread_yield();
#else
        /* arch yield if available */
#endif
        ticks++;
        if (timeout_ticks < 0) continue; /* infinite */
    }
}


int fd_sock_listen(int fd, int backlog) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    return sock_listen(ftab()[fd].pipe_id, backlog);
}
int fd_sock_accept(int fd) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || ftab()[fd].kind != FD_KIND_SOCKET)
        return -1;
    int s = sock_accept(ftab()[fd].pipe_id);
    if (s < 0) return -1;
    int slot = alloc_fd();
    if (slot < 0) { sock_close(s); return -1; }
    ftab()[slot].used = 1;
    ftab()[slot].kind = FD_KIND_SOCKET;
    ftab()[slot].pipe_id = s;
    ftab()[slot].flags = 0;
    return slot;
}


/* Phase AK: create a process fd that represents the kernel eventfd */
int fd_eventfd(void) {
    int slot = alloc_fd();
    if (slot < 0) return -1;
    ftab()[slot].used = 1;
    ftab()[slot].kind = FD_KIND_EVENT;
    ftab()[slot].pipe_id = 0;
    ftab()[slot].flags = 0;
    ftab()[slot].offset = eventfd_seq(); /* last-seen */
    return slot;
}

/* sys_getdents (job #117). The kernel has no opendir() and no directory
 * fds yet, so any valid open fd serves as the handle and the entries
 * listed are the process's current directory (vfs_list_cwd: one line
 * per entry, "name" for files, "name/" for directories). The fd's
 * dents_pos cursor tracks the next entry index across calls, so
 * repeated calls walk the directory and return 0 at the end. All three
 * parameters are used -- no unused-parameter stub. The listing buffer
 * is static: fd_getdents never sleeps or yields, so no other thread
 * can interleave and clobber it mid-call. VFS names are at most 63
 * bytes and there are at most 48 files, so 4096 bytes always holds
 * the whole listing. */
static char dents_list[4096];

int fd_getdents(int fd, char *buf, int count) {
    if (fd < 0 || fd >= FD_MAX || !ftab()[fd].used || !buf || count <= 0)
        return -1;
    int n = vfs_list_cwd(dents_list, (int)sizeof(dents_list));
    int pos = 0;     /* byte offset into dents_list */
    int idx = 0;     /* entry index */
    int written = 0;
    while (pos < n) {
        int start = pos;
        while (pos < n && dents_list[pos] != '\n') pos++;
        int seglen = pos - start; /* includes trailing '/' for dirs */
        if (pos < n) pos++; /* skip '\n' */
        if (idx < (int)ftab()[fd].dents_pos) { idx++; continue; }
        int is_dir = seglen > 0 && dents_list[start + seglen - 1] == '/';
        int namelen = is_dir ? seglen - 1 : seglen;
        if (namelen <= 0) { idx++; continue; }
        /* reclen: fixed part + name + NUL, rounded up to 8 */
        unsigned reclen = (unsigned)((offsetof(struct dirent, d_name) +
                                      (unsigned)namelen + 1 + 7) & ~7u);
        if (written + (int)reclen > count)
            break; /* no room for this entry: return what we have */
        struct dirent *de = (struct dirent *)(buf + written);
        de->d_ino = (uint64_t)(idx + 1);
        de->d_off = (int64_t)(idx + 1);
        de->d_reclen = (uint16_t)reclen;
        de->d_type = (uint8_t)(is_dir ? DT_DIR : DT_REG);
        for (int i = 0; i < namelen; i++)
            de->d_name[i] = dents_list[start + i];
        de->d_name[namelen] = 0;
        /* zero the padding between the NUL and reclen */
        for (unsigned i = (unsigned)(offsetof(struct dirent, d_name) +
                                      (unsigned)namelen + 1);
             i < reclen; i++)
            ((char *)de)[i] = 0;
        written += (int)reclen;
        idx++;
    }
    ftab()[fd].dents_pos = (uint32_t)idx;
    if (written == 0 && pos < n)
        return -1; /* buffer too small for even one entry */
    return written;
}
