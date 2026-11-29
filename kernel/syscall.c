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
#if defined(__x86_64__) || defined(__amd64__)
/*
 * sys_mmap / sys_munmap (#88, #89): anonymous private mappings.
 *
 * The user window is 0x02000000..0x02400000 (see kernel/elf.c). The
 * program loads from the bottom and the user stack lives at
 * 0x02300000..0x02310000, so mmap owns the top of the window,
 * 0x02310000..0x02400000 (960 KiB), allocating top-down. Mappings are
 * tracked per pid in a small static table so munmap can find, split,
 * and free them. The VMA layer (#78-#80) is not used: it exists only
 * as unmerged single-file fragments (vma.h declares no functions and
 * vma.c does not compile), so mmap keeps its own table until the VMA
 * layer lands in a usable form. The mapping itself is x86_64-only:
 * vmm_map_user_page / pmm_alloc_frame exist only in the x86_64 build
 * (other arches use pmm_portable and have no vmm.c), so other arches
 * return SYS_ERR_NOSYS.
 */
#define MMAP_ARENA_BASE  0x02310000ULL
#define MMAP_ARENA_LIMIT 0x02400000ULL
#define MMAP_MAX_REGIONS 32

struct mmap_region {
    uint64_t addr;  /* start, page-aligned */
    uint64_t len;   /* bytes, page-rounded */
    uint64_t prot;  /* PROT_* mask */
    int      pid;
    int      used;
};

static struct mmap_region mmap_regions[MMAP_MAX_REGIONS];

static int mmap_region_overlaps(int pid, uint64_t addr, uint64_t len)
{
    for (int i = 0; i < MMAP_MAX_REGIONS; i++) {
        if (!mmap_regions[i].used || mmap_regions[i].pid != pid)
            continue;
        if (addr < mmap_regions[i].addr + mmap_regions[i].len &&
            mmap_regions[i].addr < addr + len)
            return 1;
    }
    return 0;
}

/* First-fit from the top of the arena, honouring a free hint. */
static uint64_t mmap_find_free(int pid, uint64_t hint, uint64_t len)
{
    if (hint && !(hint & 0xFFFULL) && hint >= MMAP_ARENA_BASE &&
        hint + len <= MMAP_ARENA_LIMIT && hint + len >= hint &&
        !mmap_region_overlaps(pid, hint, len))
        return hint;
    uint64_t addr = MMAP_ARENA_LIMIT - len;
    while (addr >= MMAP_ARENA_BASE) {
        if (!mmap_region_overlaps(pid, addr, len))
            return addr;
        if (addr == MMAP_ARENA_BASE)
            break;
        addr -= 0x1000ULL;
    }
    return 0;
}

static int mmap_region_add(int pid, uint64_t addr, uint64_t len, uint64_t prot)
{
    for (int i = 0; i < MMAP_MAX_REGIONS; i++) {
        if (mmap_regions[i].used)
            continue;
        mmap_regions[i].addr = addr;
        mmap_regions[i].len = len;
        mmap_regions[i].prot = prot;
        mmap_regions[i].pid = pid;
        mmap_regions[i].used = 1;
        return 0;
    }
    return -1;
}

/* sys_mmap: anonymous private mapping. a0 = addr hint (0 = choose),
 * a1 = length, a2 = PROT_* mask. Returns the address or MAP_FAILED.
 * Pages are zero-filled. PROT_NONE still reads: x86 has no per-page
 * read-disable bit, so a present user page is readable; only write
 * (VMM_WRITE) and execute (VMM_NX) can be withheld. */
static uint64_t sys_mmap(uint64_t addr, uint64_t len, uint64_t prot)
{
    if (len == 0 || len > MMAP_ARENA_LIMIT - MMAP_ARENA_BASE)
        return MAP_FAILED;
    if (prot & ~(uint64_t)(PROT_READ | PROT_WRITE | PROT_EXEC))
        return MAP_FAILED;
    struct proc *p = proc_current();
    if (!p || !p->cr3)
        return MAP_FAILED;
    uint64_t rlen = (len + 0xFFFULL) & ~0xFFFULL;
    uint64_t npages = rlen >> 12;
    /* One frame per page, plus one for the 2M split if the arena block
     * is still large-mapped. Refuse upfront rather than failing halfway
     * through the mapping loop: after the split, every level of the
     * arena's page-table walk exists, so the loop below cannot fail. */
    if (pmm_free_count() < npages + 1)
        return MAP_FAILED;
    uint64_t base = mmap_find_free(p->pid, addr, rlen);
    if (!base)
        return MAP_FAILED;
    uint64_t flags = VMM_USER;
    if (prot & PROT_WRITE)
        flags |= VMM_WRITE;
    if (!(prot & PROT_EXEC))
        flags |= VMM_NX;
    if (vmm_split_2m_user_page(p->cr3, base) != 0)
        return MAP_FAILED;
    for (uint64_t off = 0; off < rlen; off += 0x1000ULL) {
        uint64_t frame = pmm_alloc_frame();
        if (!frame)
            return MAP_FAILED; /* pre-checked: cannot happen */
        volatile uint8_t *z = (volatile uint8_t *)(uintptr_t)frame;
        for (uint64_t i = 0; i < 0x1000ULL; i++)
            z[i] = 0;
        if (vmm_map_user_page(p->cr3, base + off, frame, flags) != 0)
            return MAP_FAILED; /* pre-checked + split: cannot happen */
    }
    if (mmap_region_add(p->pid, base, rlen, prot) != 0)
        /* Table full: the mapping is live but untracked; leave it
         * mapped rather than tearing down a valid mapping. */
        return base;
    return base;
}
/* PTE bits from vmm_unmap_user_page's return (mirrors kernel/vmm.c). */
#define MMAP_PTE_ADDR_MASK 0x000FFFFFFFFFF000ULL
#define MMAP_PTE_COW       (1ULL << 9)

/* Is every page of [addr, addr+len) inside one of this pid's regions? */
static int mmap_range_tracked(int pid, uint64_t addr, uint64_t len)
{
    for (uint64_t off = 0; off < len; off += 0x1000ULL) {
        uint64_t va = addr + off;
        int found = 0;
        for (int i = 0; i < MMAP_MAX_REGIONS; i++) {
            if (!mmap_regions[i].used || mmap_regions[i].pid != pid)
                continue;
            if (va >= mmap_regions[i].addr &&
                va < mmap_regions[i].addr + mmap_regions[i].len) {
                found = 1;
                break;
            }
        }
        if (!found)
            return 0;
    }
    return 1;
}

/* Remove [addr, addr+len) from this pid's tracked regions, splitting a
 * region when the range punches a hole in its middle. If no free slot
 * exists for the spill half, that tail becomes untracked (its pages
 * stay mapped; a later munmap of it returns -1). */
static void mmap_region_remove(int pid, uint64_t addr, uint64_t len)
{
    uint64_t end = addr + len;
    for (int i = 0; i < MMAP_MAX_REGIONS; i++) {
        if (!mmap_regions[i].used || mmap_regions[i].pid != pid)
            continue;
        uint64_t rstart = mmap_regions[i].addr;
        uint64_t rend = rstart + mmap_regions[i].len;
        if (end <= rstart || addr >= rend)
            continue;
        if (addr <= rstart && end >= rend) {
            mmap_regions[i].used = 0; /* fully covered */
            continue;
        }
        if (addr <= rstart) {
            mmap_regions[i].addr = end;
            mmap_regions[i].len = rend - end;
            continue;
        }
        if (end >= rend) {
            mmap_regions[i].len = addr - rstart;
            continue;
        }
        /* Middle punch: shrink to the head, spill the tail. */
        mmap_regions[i].len = addr - rstart;
        for (int j = 0; j < MMAP_MAX_REGIONS; j++) {
            if (mmap_regions[j].used)
                continue;
            mmap_regions[j].addr = end;
            mmap_regions[j].len = rend - end;
            mmap_regions[j].prot = mmap_regions[i].prot;
            mmap_regions[j].pid = pid;
            mmap_regions[j].used = 1;
            break;
        }
    }
}

/* sys_munmap: unmap a range previously mapped by sys_mmap. a0 = addr,
 * a1 = length (both page-aligned), a2 unused. Returns 0 or -1.
 * The range must lie in the mmap arena and be fully covered by this
 * process's tracked mappings, so program text and the user stack can
 * never be unmapped through here. Frames are returned to the PMM,
 * except COW-shared frames (fork shares mmap pages read-only): those
 * are unmapped but left allocated, since the other sharer still owns
 * them — freeing one would corrupt it. That leaks the frame until
 * frame refcounts (#83) land; the kernel never frees user pages on
 * exit either, so this matches current behaviour. */
static int sys_munmap(uint64_t addr, uint64_t len)
{
    if (len == 0 || (addr & 0xFFFULL) || (len & 0xFFFULL))
        return -1;
    if (addr < MMAP_ARENA_BASE || addr + len > MMAP_ARENA_LIMIT ||
        addr + len < addr)
        return -1;
    struct proc *p = proc_current();
    if (!p || !p->cr3)
        return -1;
    if (!mmap_range_tracked(p->pid, addr, len))
        return -1;
    for (uint64_t off = 0; off < len; off += 0x1000ULL) {
        uint64_t pte = vmm_unmap_user_page(p->cr3, addr + off);
        if (!(pte & VMM_PRESENT))
            continue; /* tracked but not present: table inconsistency */
        if (pte & MMAP_PTE_COW)
            continue; /* fork-shared: unmapped, frame stays owned */
        pmm_free_frame(pte & MMAP_PTE_ADDR_MASK);
    }
    mmap_region_remove(p->pid, addr, len);
    return 0;
}
#endif /* __x86_64__ || __amd64__ */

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
    case SYS_CLOCK_GETTIME: {
        /* a0 = clockid (0 REALTIME, 1 MONOTONIC), a1 = timespec* out.
           Time base is the PIT tick (~100 Hz) since boot. No CMOS RTC
           yet (#119 not landed), so REALTIME reads the same
           seconds-since-boot as MONOTONIC; the RTC job will rebase
           REALTIME onto wall time when it lands. */
        uint64_t clockid = a0;
        struct cios_timespec *tp = (struct cios_timespec *)(uintptr_t)a1;
        struct cios_timespec ts;
        uint64_t ticks;
        if (clockid != (uint64_t)CLOCK_REALTIME &&
            clockid != (uint64_t)CLOCK_MONOTONIC)
            return (uint64_t)(int64_t)-1;
        if (!tp)
            return (uint64_t)(int64_t)-1;
        ticks = SY_TICKS();
        ts.tv_sec = (int64_t)(ticks / 100);
        ts.tv_nsec = (int64_t)((ticks % 100) * 10000000ULL);
        if (copy_to_user(tp, &ts, sizeof(ts)) < 0)
            return (uint64_t)(int64_t)-1;
        return 0;
    }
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
    case SYS_SIGACTION: {
        /* a0 = signum, a1 = act* (may be NULL), a2 = oldact* (may be NULL).
           The old disposition is copied out first, then the new one is
           installed. The sa_mask takes effect while the handler runs
           (at delivery, #127); it does not change the blocked mask now. */
        int signum = (int)a0;
        const struct sigaction *act =
            (const struct sigaction *)(uintptr_t)a1;
        struct sigaction *oldact = (struct sigaction *)(uintptr_t)a2;
        struct proc *p = proc_current();
        struct sigaction newa;
        if (!p)
            return (uint64_t)(int64_t)-1;
        if (signum < 1 || signum >= NSIG)
            return (uint64_t)(int64_t)-1;
        if (signum == SIGKILL || signum == SIGSTOP)
            return (uint64_t)(int64_t)-1; /* cannot catch or ignore */
        if (oldact) {
            struct sigaction cur;
            cur.sa_handler = p->sig_actions[signum].sa_handler;
            cur.sa_mask = p->sig_actions[signum].sa_mask;
            cur.sa_flags = p->sig_actions[signum].sa_flags;
            if (copy_to_user(oldact, &cur, sizeof(cur)) < 0)
                return (uint64_t)(int64_t)-1;
        }
        if (act) {
            if (copy_from_user(&newa, act, sizeof(newa)) < 0)
                return (uint64_t)(int64_t)-1;
            if (newa.sa_handler != SIG_DFL && newa.sa_handler != SIG_IGN) {
                /* A real handler must be a user address. */
                if (!access_ok((const void *)newa.sa_handler, 1))
                    return (uint64_t)(int64_t)-1;
            }
            p->sig_actions[signum].sa_handler = newa.sa_handler;
            p->sig_actions[signum].sa_mask = newa.sa_mask;
            p->sig_actions[signum].sa_flags = newa.sa_flags;
        }
        return 0;
    }
    case SYS_SIGRETURN: {
        /* a0 = struct sigframe* on the user stack, built by the signal
           delivery path (#127) before invoking the handler. Restores
           the blocked mask saved in the frame and drops the handled
           signal from the pending mask. The actual return to the
           interrupted context is done by the delivery stub
           (sigreturn_stub in boot/interrupts.asm); this call only
           restores kernel-side signal state and returns 0. There is no
           delivery yet that can check "inside a handler": the stub in
           #127 is a placeholder, so the only validation available is
           the frame's signal number and the user range check. */
        const struct sigframe *frame =
            (const struct sigframe *)(uintptr_t)a0;
        struct sigframe fr;
        struct proc *p = proc_current();
        if (!p || !frame)
            return (uint64_t)(int64_t)-1;
        if (copy_from_user(&fr, frame, sizeof(fr)) < 0)
            return (uint64_t)(int64_t)-1;
        if (fr.sig < 1 || fr.sig >= NSIG)
            return (uint64_t)(int64_t)-1;
        /* Only bits for signals 1..31 survive the restore. */
        p->sig_blocked = fr.blocked_mask & ((1u << (NSIG - 1)) - 1u);
        p->sig_pending &= ~SIGSET_BIT(fr.sig);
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
#if defined(__x86_64__) || defined(__amd64__)
        /* M2 (job #94): sleep on the timer wait queue instead of
         * spinning in the syscall -- the thread blocks and other
         * threads run until the wake tick. */
        timer_sleep_until(SY_TICKS() + n);
#else
        uint64_t start = SY_TICKS();
        while (SY_TICKS() - start < n) {
            __asm__ volatile ("wfe" ::: "memory");
        }
#endif
        return 0;
    }
    case SYS_NANOSLEEP: {
        /* a0 = req timespec*, a1 = rem timespec* (may be NULL).
           No signal delivery exists yet that can interrupt a sleep
           (#127's frame delivery is a placeholder asm stub), so the
           sleep always runs to completion: rem is zeroed, 0 returned. */
        const struct cios_timespec *req =
            (const struct cios_timespec *)(uintptr_t)a0;
        struct cios_timespec *rem = (struct cios_timespec *)(uintptr_t)a1;
        struct cios_timespec rq;
        struct cios_timespec zero;
        uint64_t total_ticks;
        uint64_t start;
        if (!req)
            return (uint64_t)(int64_t)-1;
        if (copy_from_user(&rq, req, sizeof(rq)) < 0)
            return (uint64_t)(int64_t)-1;
        if (rq.tv_sec < 0 || rq.tv_nsec < 0 || rq.tv_nsec >= 1000000000LL)
            return (uint64_t)(int64_t)-1;
        if (rq.tv_sec > 1000)
            total_ticks = 100000; /* cap ~1000s, like SYS_SLEEP */
        else
            total_ticks = (uint64_t)rq.tv_sec * 100ULL +
                (uint64_t)((rq.tv_nsec + 9999999LL) / 10000000LL);
        start = SY_TICKS();
        while (SY_TICKS() - start < total_ticks) {
#if defined(__x86_64__) || defined(__amd64__)
            __asm__ volatile ("hlt");
#else
            __asm__ volatile ("wfe" ::: "memory");
#endif
        }
        if (rem) {
            zero.tv_sec = 0;
            zero.tv_nsec = 0;
            if (copy_to_user(rem, &zero, sizeof(zero)) < 0)
                return (uint64_t)(int64_t)-1;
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
    case SYS_MMAP:
#if defined(__x86_64__) || defined(__amd64__)
        return sys_mmap(a0, a1, a2);
#else
        (void)a0; (void)a1; (void)a2;
        return SYS_ERR_NOSYS;
#endif
    case SYS_MUNMAP:
#if defined(__x86_64__) || defined(__amd64__)
        return (uint64_t)(int64_t)sys_munmap(a0, a1);
#else
        (void)a0; (void)a1; (void)a2;
        return SYS_ERR_NOSYS;
#endif
    case SYS_SETPGID:
        return (uint64_t)(int64_t)proc_setpgid((int)a0, (int)a1);
    case SYS_GETPGID:
        return (uint64_t)(int64_t)proc_getpgid((int)a0);
    case SYS_SETSID:
        return (uint64_t)(int64_t)proc_setsid();
    case SYS_TCSETPGRP:
        return (uint64_t)(int64_t)console_tcsetpgrp((int)a0);
    case SYS_TCGETPGRP:
        return (uint64_t)(int64_t)console_tcgetpgrp();
    case SYS_GETUID:
        return (uint64_t)proc_getuid();
    case SYS_SETUID:
        return (uint64_t)(int64_t)proc_setuid((int)a0);
    case SYS_GETGID:
        return (uint64_t)proc_getgid();
    case SYS_SETGID:
        return (uint64_t)(int64_t)proc_setgid((int)a0);
    case SYS_GETEUID:
        return (uint64_t)proc_geteuid();
    case SYS_SETEUID:
        return (uint64_t)(int64_t)proc_seteuid((int)a0);
    case SYS_GETEGID:
        return (uint64_t)proc_getegid();
    case SYS_SETEGID:
        return (uint64_t)(int64_t)proc_setegid((int)a0);
    default:
        return SYS_ERR_NOSYS;
    }
}
