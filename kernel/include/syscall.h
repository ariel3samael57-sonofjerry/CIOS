#pragma once
#include <stdint.h>

/*
 * CIOS stable syscall numbers (all arches).
 * Args: a0, a1, a2 (arch calling convention maps registers).
 */
#define SYS_EXIT      0
#define SYS_WRITE     1   /* write(fd, buf, len) — fd 1/2 = console */
#define SYS_YIELD     2
#define SYS_GETTICKS  3
#define SYS_GETPID    4
#define SYS_SPAWN     5   /* kernel helper: create process slot */
#define SYS_OPEN      6   /* open(path) → fd */
#define SYS_READ      7   /* read(fd, buf, len) */
#define SYS_CLOSE     8   /* close(fd) */
#define SYS_FB_INFO   9   /* fb_info(struct fb_user_info*) */
#define SYS_FB_FILL  10   /* fb_fill(x,y,w,h packed / color) — see dispatch */
#define SYS_FB_TEXT  11   /* fb_text(x,y,str) */
#define SYS_POLL_IN  12   /* poll input: returns scancode or -1; mouse via side channel */
#define SYS_FORK     13   /* fork — parent gets child pid, child gets 0 (user path limited in 0.25) */
#define SYS_WAIT     14   /* wait(&status) — reap one zombie child */
#define SYS_GETPPID  15
#define SYS_EXEC     16   /* execve(path) — replace current image */
#define SYS_KILL     17   /* kill(pid, sig) */
#define SYS_MOUSE    18   /* mouse(struct fb_mouse *out) */
#define SYS_FB_FLUSH 19   /* flush / damage notify */
#define SYS_LISTDIR  20   /* listdir(buf, max) → bytes written */
#define SYS_SLEEP    21   /* sleep(ticks) — PIT/arch ticks @ ~100Hz */
#define SYS_DAMAGE_POST 22 /* post damage rect: a0=x<<16|y a1=w<<16|h */
#define SYS_DAMAGE_POLL 23 /* poll damage: returns packed rect or 0 */
#define SYS_PIPE        24 /* pipe: returns (wfd<<32)|rfd or -1 */
#define SYS_DISPLAY_CLAIM  25 /* claim FB: a0=1 kernel a0=2 userspace */
#define SYS_DISPLAY_RELEASE 26
#define SYS_DISPLAY_QUERY  27 /* returns (mode<<32)|pid */
#define SYS_SHM_CREATE     28 /* a0=name ptr, a1=w, a2=h → id */
#define SYS_SHM_ATTACH     29 /* a0=name → id */
#define SYS_SHM_WRITE      30 /* a0=id|off<<16, a1=buf, a2=len */
#define SYS_SHM_BLIT       31 /* a0=id, a1=x<<16|y */
#define SYS_SOCKET         32 /* domain, type → sockfd */
#define SYS_CONNECT        33 /* sockfd, ip, port */
#define SYS_SEND           34 /* sockfd, buf, len */
#define SYS_RECV           35 /* sockfd, buf, max */
#define SYS_SOCKCLOSE      36 /* sockfd */
#define SYS_POLL           37 /* a0=pollfd*, a1=nfds, a2=timeout_ticks */
#define SYS_LISTEN         38 /* fd, backlog */
#define SYS_ACCEPT         39 /* fd → new process fd */
#define SYS_EVENTFD_READ   40 /* returns and clears event count */
#define SYS_EVENTFD_PENDING 41 /* non-zero if signaled */
#define SYS_EVENTFD_CREATE  42 /* returns pollable process fd */
#define SYS_VFS_LIST        43 /* a0=buf, a1=max → length */
#define SYS_CHDIR           44 /* a0=path → 0 or -1 */
#define SYS_GETCWD          45 /* a0=buf, a1=max → length */
#define SYS_MKDIR           46 /* a0=path → 0 or -1 */
#define SYS_UNLINK          47 /* a0=path → 0 or -1 */
#define SYS_WRITE_PATH      48 /* a0=path, a1=buf, a2=len */
#define SYS_MMAP            49 /* mmap(addr, len, prot) — anonymous private only */
#define SYS_MUNMAP          50 /* munmap(addr, len) */
#define SYS_SETPGID         51 /* setpgid(pid, pgid) — 0 pid = self, 0 pgid = pid */
#define SYS_GETPGID         52 /* getpgid(pid) — 0 = self */
#define SYS_SETSID          53 /* setsid() — new session, returns sid or -1 */
#define SYS_TCSETPGRP       58 /* tcsetpgrp(pgid) — set tty foreground group */
#define SYS_TCGETPGRP       59 /* tcgetpgrp() — get tty foreground group */

/* sys_munmap calling convention (3-arg dispatch: a0, a1, a2; a2 unused).
 * a0 is the start address and a1 the length; both must be page-aligned
 * and the range must lie inside the mmap arena and be fully covered by
 * this process's tracked mappings (see kernel/syscall.c). Returns 0,
 * or (uint64_t)-1 on error. Partial unmaps shrink or split the
 * tracked region.
 */

/* sys_mmap calling convention (3-arg dispatch: a0, a1, a2).
 * Only anonymous private mappings are implemented (#88): there is no
 * fd/offset — MAP_PRIVATE | MAP_ANONYMOUS is implied. a0 is an address
 * hint (0 = let the kernel choose); a1 is the length in bytes; a2 is
 * the protection mask below. Returns the mapped address, or
 * (uint64_t)-1 (MAP_FAILED) on error.
 */
#define PROT_NONE   0
#define PROT_READ   1
#define PROT_WRITE  2
#define PROT_EXEC   4
#define MAP_PRIVATE    0x02
#define MAP_ANONYMOUS  0x20
#define MAP_FAILED     ((uint64_t)-1)
#define SYS_CLOCK_GETTIME   54 /* clock_gettime(clockid, struct cios_timespec*) */
#define SYS_NANOSLEEP         55 /* nanosleep(req, rem) — req/rem are struct cios_timespec* */

/* struct timespec for SYS_CLOCK_GETTIME / SYS_NANOSLEEP (#121, #122).
   No <time.h> in this freestanding kernel; layout matches POSIX
   (int64 seconds + int64 nanoseconds) so userland can reuse its own
   struct timespec. */
struct cios_timespec {
    int64_t tv_sec;
    int64_t tv_nsec;
};

#define CLOCK_REALTIME  0
#define CLOCK_MONOTONIC 1
#define SYS_SIGACTION         56 /* sigaction(signum, act*, oldact*) */
#define SYS_SIGRETURN         57 /* sigreturn(frame*) — restore blocked mask */
#define SYS_GETUID            60 /* getuid() -> uid */
#define SYS_SETUID            61 /* setuid(a0) -> 0 or -1 */
#define SYS_GETGID            62 /* getgid() -> gid */
#define SYS_SETGID            63 /* setgid(a0) -> 0 or -1 */
#define SYS_GETEUID           64 /* geteuid() -> euid */
#define SYS_SETEUID           65 /* seteuid(a0) -> 0 or -1 */
#define SYS_GETEGID           66 /* getegid() -> egid */
#define SYS_SETEGID           67 /* setegid(a0) -> 0 or -1 */

/* Return value for unknown syscall */
#define SYS_ERR_NOSYS ((uint64_t)-1)

uint64_t syscall_dispatch(uint64_t num, uint64_t a0, uint64_t a1, uint64_t a2);
