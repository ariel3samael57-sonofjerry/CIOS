#include "include/syscall.h"
#include "include/uaccess.h"
#include "include/proc.h"
#include "include/fd.h"
#include "include/eventfd.h"
#include "include/vfs.h"
#include "include/proc.h"
#include "include/policy.h"
#include "include/observe.h"
#include "include/proc.h"

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#include "include/learn.h"
#include "include/display.h"
#include "include/shm.h"
#include "include/socket.h"
#include "include/ps2.h"
#define SY_WRITE(s) console_write(s)
#define SY_WRITE_DEC(v) console_write_dec(v)
#define SY_TICKS() timer_ticks()
#define SY_YIELD() thread_yield()
#define HAVE_FB 1
#else
#include "include/arch_hal.h"
#define SY_WRITE(s) arch_write(s)
static void sy_write_dec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) { char c[2] = { buf[i], 0 }; arch_write(c); }
}
#define SY_WRITE_DEC(v) sy_write_dec(v)
#define SY_TICKS() arch_timer_ticks()
#define SY_YIELD() ((void)0)
#define HAVE_FB 0
#endif

/* Userspace-visible FB info (must match userland/libc.h) */
struct fb_user_info {
    uint32_t width;
    uint32_t height;
    uint32_t pitch;
    uint32_t bpp;
    uint32_t active;
};

/* Phase T */ void learn_note_syscall(void);

/* #112: bounce buffer for SYS_READ/SYS_WRITE. User pointers are never
   passed to fd_read/fd_write: data goes user -> copy_from_user -> this
   buffer -> fd_write (and the reverse for reads), in chunks. Static:
   syscall dispatch is single-threaded (no SMP yet), so one buffer is
   enough and no per-call allocation is needed. */
static char sys_io_buf[4096];
uint64_t syscall_dispatch(uint64_t num, uint64_t a0, uint64_t a1, uint64_t a2) {
    if (policy_check(num) < 0)
        return (uint64_t)(int64_t)-1;
    /* Sample observation: skip high-frequency yield/ticks noise */
    learn_note_syscall();
    if (num != SYS_YIELD && num != SYS_GETTICKS && num != SYS_POLL_IN)
        observe_post(OBS_KIND_SYSCALL, (uint32_t)num, (uint32_t)a0,
                     (uint32_t)proc_getpid());
    switch (num) {
    case SYS_EXIT:
        proc_exit((int)a0);
        return 0;
    case SYS_WRITE: {
        int fd;
        const char *buf;
        int len;
        if (a2 == 0 && a0 > (uint64_t)FD_MAX) {
            fd = 1;
            buf = (const char *)(uintptr_t)a0;
            len = (int)a1;
        } else {
            fd = (int)a0;
            buf = (const char *)(uintptr_t)a1;
            len = (int)a2;
        }
        if (!buf || fd_kind(fd) < 0)
            return (uint64_t)(int64_t)-1;
        if (len <= 0)
            return 0; /* nothing to write; never touch the user pointer */
        /* Validate the whole user range up front: a bad pointer fails
           here, before any byte is consumed from the fd. */
        if (!access_ok(buf, (size_t)len))
            return (uint64_t)(int64_t)-1;
        int done = 0;
        int kind = fd_kind(fd);
        while (done < len) {
            int chunk = len - done;
            if (chunk > (int)sizeof(sys_io_buf))
                chunk = (int)sizeof(sys_io_buf);
            if (copy_from_user(sys_io_buf, buf + done, (size_t)chunk) < 0)
                return (uint64_t)(int64_t)-1;
            int w = fd_write(fd, sys_io_buf, chunk);
            if (w < 0)
                return done > 0 ? (uint64_t)(int64_t)done
                                : (uint64_t)(int64_t)w;
            if (w == 0) {
                /* fd_write returns 0 (not a count) for FILE fds:
                   vfs_write wrote the whole chunk. Counted fds
                   (console/pipe/socket) never return 0 for a
                   non-empty write, so 0 there means no progress. */
                if (kind == FD_KIND_FILE) {
                    done += chunk;
                    continue;
                }
                break;
            }
            done += w;
            if (w < chunk)
                break; /* short write (pipe full, etc.) */
        }
        return (uint64_t)(int64_t)done;
    }
    case SYS_YIELD:
        SY_YIELD();
        return 0;
    case SYS_GETTICKS:
        return SY_TICKS();
    case SYS_GETPID:
        return (uint64_t)proc_getpid();
    case SYS_SPAWN: {
        const char *name = (const char *)(uintptr_t)a0;
        int pid = proc_spawn(name ? name : "proc");
        return (uint64_t)(int64_t)pid;
    }
    case SYS_OPEN: {
        const char *path = (const char *)(uintptr_t)a0;
        int fd = fd_open(path);
        return (uint64_t)(int64_t)fd;
    }
    case SYS_READ: {
        int fd = (int)a0;
        char *buf = (char *)(uintptr_t)a1;
        int len = (int)a2;
        if (len <= 0)
            return (uint64_t)(int64_t)-1; /* matches fd_read's max <= 0 */
        if (!buf || !access_ok(buf, (size_t)len))
            return (uint64_t)(int64_t)-1;
        int done = 0;
        while (done < len) {
            int chunk = len - done;
            if (chunk > (int)sizeof(sys_io_buf))
                chunk = (int)sizeof(sys_io_buf);
            int r = fd_read(fd, sys_io_buf, chunk);
            if (r < 0)
                return done > 0 ? (uint64_t)(int64_t)done
                                : (uint64_t)(int64_t)r;
            if (r == 0)
                break; /* EOF / no data */
            if (copy_to_user(buf + done, sys_io_buf, (size_t)r) < 0)
                return (uint64_t)(int64_t)-1;
            done += r;
            if (r < chunk)
                break; /* short read: EOF or end of available data */
        }
        return (uint64_t)(int64_t)done;
    }
    case SYS_CLOSE: {
        int r = fd_close((int)a0);
        return (uint64_t)(int64_t)r;
    }
#if HAVE_FB
    case SYS_FB_INFO: {
        struct fb_user_info *info = (struct fb_user_info *)(uintptr_t)a0;
        if (!info) return (uint64_t)(int64_t)-1;
        if (!fb_active()) {
            info->width = info->height = info->pitch = info->bpp = 0;
            info->active = 0;
            return 0;
        }
        info->width = fb_width();
        info->height = fb_height();
        info->pitch = fb_width() * 4;
        info->bpp = 32;
        info->active = 1;
        return 0;
    }
    case SYS_FB_FILL: {
        if (!display_may_draw()) return (uint64_t)(int64_t)-1;
        /* a0 = (x<<16)|y  a1 = (w<<16)|h  a2 = color */
        if (!fb_active()) return (uint64_t)(int64_t)-1;
        int x = (int)(a0 >> 16);
        int y = (int)(a0 & 0xFFFF);
        int w = (int)(a1 >> 16);
        int h = (int)(a1 & 0xFFFF);
        fb_fill_rect(x, y, w, h, (uint32_t)a2);
        return 0;
    }
    case SYS_FB_TEXT: {
        if (!display_may_draw()) return (uint64_t)(int64_t)-1;
        /* a0 = (x<<16)|y  a1 = str  a2 = fg */
        if (!fb_active()) return (uint64_t)(int64_t)-1;
        int x = (int)(a0 >> 16);
        int y = (int)(a0 & 0xFFFF);
        const char *s = (const char *)(uintptr_t)a1;
        if (!s) return (uint64_t)(int64_t)-1;
        fb_draw_string(x, y, s, (uint32_t)a2, 0x24283B);
        return 0;
    }
    case SYS_POLL_IN: {
        /* return scancode or (uint64_t)-1 */
        int sc = ps2_poll_key();
        if (sc < 0) return (uint64_t)(int64_t)-1;
        return (uint64_t)(uint32_t)sc;
    }
#endif
    case SYS_FORK:
        return (uint64_t)(int64_t)proc_fork();
    case SYS_WAIT: {
        int st = 0;
        int pid = proc_wait(&st);
        if (a0) {
            int *user_st = (int *)(uintptr_t)a0;
            *user_st = st;
        }
        return (uint64_t)(int64_t)pid;
    }
    case SYS_GETPPID:
        return (uint64_t)(int64_t)proc_getppid();
    case SYS_EXEC: {
        extern int proc_exec(const char *path);
        const char *path = (const char *)(uintptr_t)a0;
        int r = proc_exec(path);
        return (uint64_t)(int64_t)r;
    }
    case SYS_KILL: {
        extern void proc_signal(int pid, int sig);
        proc_signal((int)a0, (int)a1);
        return 0;
    }

#if HAVE_FB
    case SYS_MOUSE: {
        struct { int x, y, buttons, present; } *m =
            (void *)(uintptr_t)a0;
        if (!m) return (uint64_t)(int64_t)-1;
        {
            struct ps2_mouse pm;
            ps2_mouse_poll(&pm);
            m->x = pm.x;
            m->y = pm.y;
            m->buttons = pm.buttons;
            m->present = pm.present;
        }
        return 0;
    }
    case SYS_FB_FLUSH: {
        /* a0/a1 optional damage; if zero, full-screen notify */
        if (a0 || a1) {
            int x = (int)((a0 >> 16) & 0xFFFF);
            int y = (int)(a0 & 0xFFFF);
            int w = (int)((a1 >> 16) & 0xFFFF);
            int h = (int)(a1 & 0xFFFF);
            damage_post(x, y, w, h);
        } else if (fb_active()) {
            damage_post(0, 0, (int)fb_width(), (int)fb_height());
        }
        return 0;
    }
        return 0;
#endif
    case SYS_SLEEP: {
        uint64_t n = a0;
        if (n > 100000) n = 100000; /* cap ~1000s at 100Hz */
        uint64_t start = SY_TICKS();
        while (SY_TICKS() - start < n) {
#if defined(__x86_64__) || defined(__amd64__)
            __asm__ volatile ("hlt");
#else
            __asm__ volatile ("wfe" ::: "memory");
#endif
        }
        return 0;
    }
    case SYS_LISTDIR: {
        char *buf = (char *)(uintptr_t)a0;
        int max = (int)a1;
        if (!buf || max <= 0) return (uint64_t)(int64_t)-1;
#if defined(__x86_64__) || defined(__amd64__)
        extern int vfs_list(char *out, int max);
        int n = vfs_list(buf, max);
        return (uint64_t)(int64_t)n;
#else
        return (uint64_t)(int64_t)-1;
#endif
    }
    case SYS_DAMAGE_POST: {
        /* a0=x:y packed, a1=w:h packed, a2=client id (P4) */
        int x = (int)((a0 >> 16) & 0xFFFF);
        int y = (int)(a0 & 0xFFFF);
        int w = (int)((a1 >> 16) & 0xFFFF);
        int h = (int)(a1 & 0xFFFF);
        int client = (int)a2;
        extern int damage_post_client(int, int, int, int, int);
        return (uint64_t)(int64_t)damage_post_client(client, x, y, w, h);
    }
    case SYS_DAMAGE_POLL:
        return damage_poll();
    case SYS_PIPE: {
        int rfd = -1, wfd = -1;
        if (fd_pipe(&rfd, &wfd) != 0)
            return (uint64_t)(int64_t)-1;
        return ((uint64_t)(uint32_t)wfd << 32) | (uint32_t)rfd;
    }
    case SYS_DISPLAY_CLAIM:
        return (uint64_t)(int64_t)display_claim((int)a0);
    case SYS_DISPLAY_RELEASE:
        display_release();
        return 0;
    case SYS_DISPLAY_QUERY:
        return ((uint64_t)(uint32_t)display_owner() << 32) | (uint32_t)display_owner_pid();
    case SYS_SHM_CREATE: {
        const char *name = (const char *)(uintptr_t)a0;
        return (uint64_t)(int64_t)shm_create(name, (uint32_t)a1, (uint32_t)a2);
    }
    case SYS_SHM_ATTACH: {
        const char *name = (const char *)(uintptr_t)a0;
        return (uint64_t)(int64_t)shm_attach(name);
    }
    case SYS_SHM_WRITE: {
        int id = (int)(a0 & 0xffff);
        uint32_t off = (uint32_t)(a0 >> 16);
        return (uint64_t)(int64_t)shm_write(id, off, (const void *)(uintptr_t)a1, (uint32_t)a2);
    }
    case SYS_SHM_BLIT: {
        int id = (int)a0;
        int x = (int)((a1 >> 16) & 0xffff);
        int y = (int)(a1 & 0xffff);
        if (!display_may_draw()) return (uint64_t)(int64_t)-1;
        return (uint64_t)(int64_t)shm_blit(id, x, y);
    }
    case SYS_SOCKET:
        return (uint64_t)(int64_t)fd_socket((int)a0, (int)a1);
    case SYS_CONNECT:
        return (uint64_t)(int64_t)fd_sock_connect((int)a0, (uint32_t)a1, (uint16_t)a2);
    case SYS_SEND:
        return (uint64_t)(int64_t)fd_sock_send((int)a0, (const void *)(uintptr_t)a1, (int)a2);
    case SYS_RECV:
        return (uint64_t)(int64_t)fd_sock_recv((int)a0, (void *)(uintptr_t)a1, (int)a2);
    case SYS_SOCKCLOSE:
        return (uint64_t)(int64_t)fd_sock_close((int)a0);
    case SYS_POLL: {
        struct pollfd *fds = (struct pollfd *)(uintptr_t)a0;
        int nfds = (int)a1;
        int timeout = (int)a2;
        return (uint64_t)(int64_t)fd_poll_multi(fds, nfds, timeout);
    }
    case SYS_LISTEN:
        return (uint64_t)(int64_t)fd_sock_listen((int)a0, (int)a1);
    case SYS_ACCEPT:
        return (uint64_t)(int64_t)fd_sock_accept((int)a0);
    case SYS_EVENTFD_READ:
        return (uint64_t)(uint32_t)eventfd_read();
    case SYS_EVENTFD_PENDING:
        return (uint64_t)(uint32_t)eventfd_pending();
    case SYS_EVENTFD_CREATE:
        return (uint64_t)(int64_t)fd_eventfd();
    case SYS_VFS_LIST: {
        char *buf = (char *)(uintptr_t)a0;
        int max = (int)a1;
        if (!buf || max <= 0) return (uint64_t)(int64_t)-1;
        return (uint64_t)(int64_t)vfs_list(buf, max);
    }
    case SYS_CHDIR: {
        const char *path = (const char *)(uintptr_t)a0;
        /* Phase AR: go through process cwd (which syncs VFS) */
        return (uint64_t)(int64_t)proc_chdir(path);
    }
    case SYS_GETCWD: {
        char *buf = (char *)(uintptr_t)a0;
        int max = (int)a1;
        if (!buf || max <= 0) return (uint64_t)(int64_t)-1;
        const char *c = proc_getcwd();
        int i = 0;
        while (c[i] && i < max - 1) { buf[i] = c[i]; i++; }
        buf[i] = 0;
        return (uint64_t)(int64_t)i;
    }
    case SYS_MKDIR: {
        const char *path = (const char *)(uintptr_t)a0;
        return (uint64_t)(int64_t)vfs_mkdir(path);
    }
    case SYS_UNLINK: {
        const char *path = (const char *)(uintptr_t)a0;
        return (uint64_t)(int64_t)vfs_unlink(path);
    }
    case SYS_WRITE_PATH: {
        const char *path = (const char *)(uintptr_t)a0;
        const char *buf = (const char *)(uintptr_t)a1;
        int len = (int)a2;
        return (uint64_t)(int64_t)vfs_write(path, buf, len);
    }
    default:
        return SYS_ERR_NOSYS;
    }
}
