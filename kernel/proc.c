#include "include/proc.h"

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
static void pwrite(const char *s) { console_write(s); }
static void pwrite_dec(uint64_t v) { console_write_dec(v); }
static uint64_t kernel_cr3_saved;
#else
#include "include/arch_hal.h"
static void pwrite(const char *s) { arch_write(s); }
static void pwrite_dec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) {
        char c[2] = { buf[i], 0 };
        arch_write(c);
    }
}
static uint64_t kernel_cr3_saved;
#endif

static struct proc table[PROC_MAX];
static int current_pid;
static int next_pid = 1;
static int fg_pid = 1;
static int user_mode_depth = 0;
uint64_t kernel_exit_rsp = 0;
uint64_t kernel_exit_rbp = 0;
uint64_t kernel_exit_rsp_el1 = 0;
uint64_t kernel_exit_rsp_rv = 0;

void proc_init(void) {
#if defined(__x86_64__) || defined(__amd64__)
    kernel_cr3_saved = vmm_get_cr3();
#else
    kernel_cr3_saved = 0;
#endif
    for (int i = 0; i < PROC_MAX; i++) {
        table[i].state = PROC_UNUSED;
        table[i].pid = 0;
        table[i].ppid = 0;
        table[i].uid = 0;
        table[i].gid = 0;
        table[i].euid = 0;
        table[i].egid = 0;
        table[i].caps = 0;
        table[i].name[0] = 0;
        table[i].exit_code = 0;
        table[i].cr3 = 0;
        table[i].user_entry = 0;
        table[i].user_stack = 0;
        table[i].pending_sig = 0;
        table[i].sig_pending = 0;
        table[i].sig_blocked = 0;
        table[i].fg = 0;
        table[i].pgid = 0;
        table[i].sid = 0;
        /* #126: all dispositions start as SIG_DFL (field-wise: no
           struct copy in this freestanding kernel). */
        for (int s = 0; s < NSIG; s++) {
            table[i].sig_actions[s].sa_handler = SIG_DFL;
            table[i].sig_actions[s].sa_mask = 0;
            table[i].sig_actions[s].sa_flags = 0;
        }
    }
    table[0].pid = 1;
    table[0].ppid = 0;
    table[0].uid = 0;
    table[0].gid = 0;
    table[0].euid = 0;
    table[0].egid = 0;
    table[0].caps = CAP_ALL;
    table[0].state = PROC_RUNNING;
    table[0].name[0] = 'i'; table[0].name[1] = 'n';
    table[0].name[2] = 'i'; table[0].name[3] = 't'; table[0].name[4] = 0;
    table[0].cr3 = kernel_cr3_saved;
    table[0].fg = 1;
    table[0].pgid = 1;
    table[0].sid = 1;
    table[0].wchan = 0;
    table[0].cwd[0] = 0;
    current_pid = 1;
    next_pid = 2;
    fg_pid = 1;
}

uint64_t proc_kernel_cr3(void) { return kernel_cr3_saved; }
void proc_set_current(int pid) { current_pid = pid; }
void proc_set_cr3(struct proc *p, uint64_t cr3) { if (p) p->cr3 = cr3; }
void proc_set_fg(int pid) { fg_pid = pid; }
int  proc_fg(void) { return fg_pid; }

struct proc *proc_current(void) {
    int pid = sched_current_pid();
    if (pid == 0)
        pid = current_pid;
    for (int i = 0; i < PROC_MAX; i++)
        if (table[i].state != PROC_UNUSED && table[i].pid == pid)
            return &table[i];
    return &table[0];
}

struct proc *proc_find(int pid) {
    for (int i = 0; i < PROC_MAX; i++)
        if (table[i].state != PROC_UNUSED && table[i].pid == pid)
            return &table[i];
    return 0;
}

int proc_getpid(void) {
    int tp = sched_current_pid();
    if (tp != 0)
        return tp;
    return current_pid;
}
int proc_getppid(void) {
    struct proc *p = proc_current();
    return p ? p->ppid : 0;
}

static void set_name(struct proc *p, const char *name) {
    int n = 0;
    if (name) {
        while (name[n] && n < PROC_NAME_LEN - 1) {
            p->name[n] = name[n];
            n++;
        }
    }
    p->name[n] = 0;
}

int proc_spawn(const char *name) {
    int slot = -1;
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state == PROC_UNUSED || table[i].state == PROC_ZOMBIE) {
            slot = i;
            break;
        }
    }
    if (slot < 0) return -1;
    struct proc *p = &table[slot];
    p->pid = next_pid++;
    p->ppid = current_pid;
    p->state = PROC_RUNNABLE;
    p->exit_code = 0;
    p->pending_sig = 0;
    p->sig_pending = 0;
    p->sig_blocked = 0;
    p->fg = 0;
    {
        struct proc *cur = proc_current();
        p->pgid = cur ? cur->pgid : 1;
        p->sid = cur ? cur->sid : 1;
    }
#if defined(__x86_64__) || defined(__amd64__)
    p->cr3 = vmm_create_user_as();
    if (!p->cr3) p->cr3 = kernel_cr3_saved;
#else
    p->cr3 = 0;
#endif
    p->user_entry = 0;
    p->user_stack = 0;
    set_name(p, name);
    {
        struct proc *cur = proc_current();
        p->uid = cur ? cur->uid : 0;
        p->gid = cur ? cur->gid : 0;
        p->euid = cur ? cur->euid : 0;
        p->egid = cur ? cur->egid : 0;
        p->caps = cur ? cur->caps : 0;
    }
    /* #126: a spawned proc starts with all dispositions SIG_DFL
       (a reused zombie slot must not keep the old proc's handlers). */
    for (int s = 0; s < NSIG; s++) {
        p->sig_actions[s].sa_handler = SIG_DFL;
        p->sig_actions[s].sa_mask = 0;
        p->sig_actions[s].sa_flags = 0;
    }
    return p->pid;
}

#if defined(__x86_64__) || defined(__amd64__)
extern void enter_user_mode(uint64_t entry, uint64_t user_stack, uint64_t *exit_slot);
/* Kernel-thread entry for a fork child: enter user mode as the child.
 * The child restarts at _start (no trap frame is saved by fork); the
 * child's flag mechanism (spawn_flag) decides whether it execs or runs
 * the child branch. Resumed here when the child exits. */
static void fork_child_run(void *arg) {
    int child_pid = (int)(uint64_t)arg;
    struct proc *c = proc_find(child_pid);
    if (!c || !c->user_entry) {
        if (c)
            c->state = PROC_ZOMBIE;
        return;
    }
    proc_set_current(child_pid);
    c->state = PROC_RUNNING;
    if (c->cr3)
        vmm_set_cr3(c->cr3);
    proc_mark_user_enter();
    enter_user_mode(c->user_entry, c->user_stack, sched_exit_frame_slot());
    /* resumed here when the child exits (return_from_user) */
}
#endif

int proc_fork(void) {
    struct proc *parent = proc_current();
    int slot = -1;
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state == PROC_UNUSED || table[i].state == PROC_ZOMBIE) {
            slot = i; break;
        }
    }
    if (slot < 0) return -1;
    struct proc *c = &table[slot];
    c->pid = next_pid++;
    c->ppid = parent->pid;
    c->state = PROC_RUNNABLE;
    c->exit_code = 0;
#if defined(__x86_64__) || defined(__amd64__)
    {
        uint64_t nas = vmm_clone_user_as(parent->cr3 ? parent->cr3 : kernel_cr3_saved);
        c->cr3 = nas ? nas : parent->cr3;
    }
#else
    c->cr3 = parent->cr3;
#endif
    c->user_entry = parent->user_entry;
    c->user_stack = parent->user_stack;
    c->pending_sig = 0;
    c->sig_pending = 0; /* fork: pending is empty in the child ... */
    c->sig_blocked = parent->sig_blocked; /* ... but the mask is inherited */
    c->fg = 0;
    c->pgid = parent->pgid;
    c->sid = parent->sid;
    c->uid = parent->uid;
    c->gid = parent->gid;
    c->euid = parent->euid;
    c->egid = parent->egid;
    c->caps = parent->caps;
    {
        int i = 0;
        while (parent->cwd[i] && i < 63) { c->cwd[i] = parent->cwd[i]; i++; }
        c->cwd[i] = 0;
    }
    {
        extern void fd_clone_from(int, int);
        fd_clone_from(parent->pid, c->pid);
    }
    /* #126: fork inherits the parent's dispositions (POSIX). */
    for (int s = 0; s < NSIG; s++) {
        c->sig_actions[s].sa_handler = parent->sig_actions[s].sa_handler;
        c->sig_actions[s].sa_mask = parent->sig_actions[s].sa_mask;
        c->sig_actions[s].sa_flags = parent->sig_actions[s].sa_flags;
    }
    set_name(c, "child");
    pwrite("[proc] fork parent=");
    pwrite_dec((uint64_t)parent->pid);
    pwrite(" child=");
    pwrite_dec((uint64_t)c->pid);
    pwrite(" as=");
    pwrite_dec(c->cr3);
    pwrite("\n");
#if defined(__x86_64__) || defined(__amd64__)
    /* Give the child a kernel thread so the scheduler can run it.
     * Without this the child stays PROC_RUNNABLE forever: no thread
     * ever enters user mode as the child. */
    {
        int tid = thread_create(fork_child_run, (void *)(uint64_t)c->pid,
                                "fork-child");
        if (tid >= 0) {
            thread_set_cr3(tid, c->cr3);
            thread_set_pid(tid, c->pid);
            thread_start(tid); /* now fully configured: may run */
        }
    }
#endif
    return c->pid;
}

int proc_wait(int *status) {
    struct proc *self = proc_current();
    for (int spin = 0; spin < 1000; spin++) {
        int found_live = 0;
        for (int i = 0; i < PROC_MAX; i++) {
            if (table[i].state == PROC_UNUSED) continue;
            if (table[i].ppid != self->pid) continue;
            if (table[i].state == PROC_ZOMBIE) {
                int pid = table[i].pid;
                if (status) *status = table[i].exit_code;
                table[i].state = PROC_UNUSED;
                table[i].pid = 0;
                pwrite("[proc] wait reaped pid=");
                pwrite_dec((uint64_t)pid);
                pwrite("\n");
                return pid;
            }
            found_live = 1;
        }
        if (!found_live) return -1;
#if defined(__x86_64__) || defined(__amd64__)
        __asm__ volatile ("pause");
#endif
    }
    pwrite("[proc] wait: timeout (children still running)\n");
    return -2;
}

void proc_signal(int pid, int sig) {
    struct proc *p = proc_find(pid);
    if (!p || p->state == PROC_ZOMBIE || p->state == PROC_UNUSED) return;
    if (sig < 1 || sig >= NSIG) return;
    p->sig_pending |= SIGSET_BIT(sig);
    p->pending_sig = sig;
    pwrite("[proc] signal ");
    pwrite_dec((uint64_t)sig);
    pwrite(" -> pid=");
    pwrite_dec((uint64_t)pid);
    pwrite("\n");
    /* A blocked signal stays pending; it is not delivered now.
       SIGKILL cannot be blocked. */
    if (sig != SIGKILL && (p->sig_blocked & SIGSET_BIT(sig)))
        return;
    if (sig == SIGINT && p->pid != 1) {
        int saved = current_pid;
        current_pid = p->pid;
        proc_exit(128 + sig);
        current_pid = saved;
    }
}

uint32_t proc_sig_pending_mask(void) {
    struct proc *p = proc_current();
    return p ? p->sig_pending : 0;
}

uint32_t proc_sig_blocked_mask(void) {
    struct proc *p = proc_current();
    return p ? p->sig_blocked : 0;
}

void proc_sig_block(int sig) {
    struct proc *p = proc_current();
    if (p && sig >= 1 && sig < NSIG)
        p->sig_blocked |= SIGSET_BIT(sig);
}

void proc_sig_unblock(int sig) {
    struct proc *p = proc_current();
    if (p && sig >= 1 && sig < NSIG)
        p->sig_blocked &= ~SIGSET_BIT(sig);
}

int proc_sig_is_blocked(int sig) {
    struct proc *p = proc_current();
    if (!p || sig < 1 || sig >= NSIG) return 0;
    return (p->sig_blocked & SIGSET_BIT(sig)) != 0;
}

int proc_sig_is_pending(int sig) {
    struct proc *p = proc_current();
    if (!p || sig < 1 || sig >= NSIG) return 0;
    return (p->sig_pending & SIGSET_BIT(sig)) != 0;
}

void proc_exit(int code) {
    struct proc *p = proc_current();
    if (p->pending_sig == SIGINT && code == 0)
        code = 128 + SIGINT;
    /* Don't zombie init if exiting from EL0 demo on pid 1 */
    if (p->pid == 1 && user_mode_depth > 0) {
        pwrite("\n[proc] user exit (init stays alive) code=");
        pwrite_dec((uint64_t)(uint32_t)code);
        pwrite("\n");
#if defined(__aarch64__)
        {
            extern void return_from_user_el0(void);
            user_mode_depth = 0;
            return_from_user_el0();
        }
#elif defined(__riscv) || defined(__riscv__)
        {
            extern void return_from_user_u(void);
            user_mode_depth = 0;
            return_from_user_u();
        }
#elif defined(__x86_64__) || defined(__amd64__)
        {
            extern void return_from_user(uint64_t *exit_slot);
            user_mode_depth = 0;
            return_from_user(sched_exit_frame_slot());
        }
#endif
    }
    p->exit_code = code;
    p->state = PROC_ZOMBIE;
    p->pending_sig = 0;
    p->sig_pending = 0;
    p->sig_blocked = 0;
    pwrite("\n[proc] exit pid=");
    pwrite_dec((uint64_t)p->pid);
    pwrite(" code=");
    pwrite_dec((uint64_t)(uint32_t)code);
    pwrite("\n");
#if defined(__x86_64__) || defined(__amd64__)
    if (kernel_cr3_saved)
        vmm_set_cr3(kernel_cr3_saved);
    thread_set_current_cr3(0);
    thread_set_current_pid(0);
#endif
    if (fg_pid == p->pid) fg_pid = 1;
    current_pid = 1;
    table[0].state = PROC_RUNNING;
#if defined(__x86_64__) || defined(__amd64__)
    /* Only unwind into enter_user_mode caller if we were in ring 3 */
    if (user_mode_depth > 0) {
        extern void return_from_user(uint64_t *exit_slot);
        user_mode_depth = 0;
        return_from_user(sched_exit_frame_slot());
        /* not reached */
    }
#endif
}

/* M5 #157: process groups (POSIX setpgid/getpgid) and sessions (setsid).
 * setpgid: pid 0 = caller, pgid 0 = pid. Target must be the caller or one
 * of its children, in the caller's session, and not a session leader.
 * The pgid must already exist in the caller's session or equal the
 * target's pid (new group). setsid: fails if the caller is already a
 * process-group leader; otherwise the caller becomes a new session
 * leader (sid = pgid = pid) and loses its controlling terminal
 * association (no ctty is tracked yet; #158 adds the console side). */
int proc_pgrp_exists(int pgid) {
    struct proc *self = proc_current();
    if (!self || pgid <= 0) return 0;
    for (int i = 0; i < PROC_MAX; i++)
        if (table[i].state != PROC_UNUSED && table[i].pgid == pgid &&
            table[i].sid == self->sid)
            return 1;
    return 0;
}

int proc_setpgid(int pid, int pgid) {
    struct proc *self = proc_current();
    if (!self) return -1;
    if (pid == 0) pid = self->pid;
    if (pgid == 0) pgid = pid;
    struct proc *t = proc_find(pid);
    if (!t) return -1;
    if (t->pid != self->pid && t->ppid != self->pid) return -1;
    if (t->sid != self->sid) return -1;
    if (t->pid == t->sid) return -1; /* session leader cannot move */
    if (pgid != t->pid && !proc_pgrp_exists(pgid)) return -1;
    t->pgid = pgid;
    return 0;
}

int proc_getpgid(int pid) {
    if (pid == 0) {
        struct proc *self = proc_current();
        return self ? self->pgid : -1;
    }
    struct proc *t = proc_find(pid);
    return t ? t->pgid : -1;
}

int proc_setsid(void) {
    struct proc *self = proc_current();
    if (!self) return -1;
    if (self->pid == self->pgid) return -1; /* already a group leader */
    self->sid = self->pid;
    self->pgid = self->pid;
    return self->pid;
}

int proc_getsid(int pid) {
    if (pid == 0) {
        struct proc *self = proc_current();
        return self ? self->sid : -1;
    }
    struct proc *t = proc_find(pid);
    return t ? t->sid : -1;
}

void proc_signal_pgrp(int pgid, int sig) {
    if (pgid <= 0) return;
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state != PROC_UNUSED &&
            table[i].state != PROC_ZOMBIE && table[i].pgid == pgid)
            proc_signal(table[i].pid, sig);
    }
}

void proc_report(void) {
    pwrite("Processes:\n");
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state == PROC_UNUSED) continue;
        pwrite("  pid=");
        pwrite_dec((uint64_t)table[i].pid);
        pwrite(" ppid=");
        pwrite_dec((uint64_t)table[i].ppid);
        pwrite(" pgid=");
        pwrite_dec((uint64_t)table[i].pgid);
        pwrite(" sid=");
        pwrite_dec((uint64_t)table[i].sid);
        pwrite(" state=");
        switch (table[i].state) {
        case PROC_RUNNABLE: pwrite("runnable"); break;
        case PROC_RUNNING:  pwrite("running"); break;
        case PROC_SLEEPING: pwrite("sleeping"); break;
        case PROC_ZOMBIE:   pwrite("zombie"); break;
        default:            pwrite("?"); break;
        }
        pwrite(" name=");
        pwrite(table[i].name);
        pwrite(" uid=");
        pwrite_dec((uint64_t)(uint32_t)table[i].uid);
        pwrite("/");
        pwrite_dec((uint64_t)(uint32_t)table[i].euid);
        pwrite(" gid=");
        pwrite_dec((uint64_t)(uint32_t)table[i].gid);
        pwrite("/");
        pwrite_dec((uint64_t)(uint32_t)table[i].egid);
        if (table[i].pid == fg_pid) pwrite(" [fg]");
        pwrite("\n");
    }
}

#if defined(__x86_64__) || defined(__amd64__) || defined(__aarch64__) || defined(__riscv) || defined(__riscv__)
void proc_mark_user_enter(void) { user_mode_depth++; }
void proc_mark_user_leave(void) {
    if (user_mode_depth > 0) user_mode_depth--;
}
#else
void proc_mark_user_enter(void) {}
void proc_mark_user_leave(void) {}
#endif

/* P3: sleep on a channel; scheduler will skip SLEEPING procs */
void proc_sleep(void *chan) {
    struct proc *p = proc_current();
    if (!p || !chan) return;
    p->wchan = chan;
    p->state = PROC_SLEEPING;
    /* If nobody else can run, avoid hard deadlock: one yield then resume */
    int others = 0;
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state == PROC_RUNNABLE ||
            (table[i].state == PROC_RUNNING && table[i].pid != p->pid))
            others++;
    }
    if (!others) {
        p->state = PROC_RUNNING;
        p->wchan = 0;
#if defined(__x86_64__) || defined(__amd64__)
        extern void thread_yield(void);
        thread_yield();
#endif
        return;
    }
#if defined(__x86_64__) || defined(__amd64__)
    {
        extern void thread_yield(void);
        while (p->state == PROC_SLEEPING)
            thread_yield();
    }
#else
    p->state = PROC_RUNNING;
    p->wchan = 0;
#endif
}

void proc_wakeup(void *chan) {
    if (!chan) return;
    for (int i = 0; i < PROC_MAX; i++) {
        if (table[i].state == PROC_SLEEPING && table[i].wchan == chan) {
            table[i].wchan = 0;
            table[i].state = PROC_RUNNABLE;
        }
    }
}

int proc_chdir(const char *path) {
    /* Sync with VFS hierarchical cwd for now (global), store on proc */
    extern int vfs_chdir(const char *path);
    extern const char *vfs_getcwd(void);
    if (vfs_chdir(path) < 0) return -1;
    struct proc *p = proc_current();
    if (!p) return 0;
    const char *g = vfs_getcwd();
    int i = 0;
    if (g && g[0] == '/') g++; /* store without leading slash */
    while (g && g[i] && i < 63) { p->cwd[i] = g[i]; i++; }
    p->cwd[i] = 0;
    return 0;
}

const char *proc_getcwd(void) {
    struct proc *p = proc_current();
    if (p && p->cwd[0]) return p->cwd;
    extern const char *vfs_getcwd(void);
    return vfs_getcwd();
}

int proc_getuid(void) {
    struct proc *p = proc_current();
    return p ? p->uid : 0;
}
int proc_getgid(void) {
    struct proc *p = proc_current();
    return p ? p->gid : 0;
}
int proc_setuid(int uid) {
    struct proc *p = proc_current();
    if (!p) return -1;
    if (p->euid != 0 && !(p->caps & CAP_ADMIN)) return -1;
    p->uid = uid;
    p->euid = uid; /* privileged setuid sets real and effective */
    if (uid != 0)
        p->caps &= ~CAP_ADMIN; /* drop admin on drop privilege */
    return 0;
}
int proc_setgid(int gid) {
    struct proc *p = proc_current();
    if (!p) return -1;
    if (p->euid != 0 && !(p->caps & CAP_ADMIN)) return -1;
    p->gid = gid;
    p->egid = gid; /* privileged setgid sets real and effective */
    return 0;
}
int proc_geteuid(void) {
    struct proc *p = proc_current();
    return p ? p->euid : 0;
}
int proc_getegid(void) {
    struct proc *p = proc_current();
    return p ? p->egid : 0;
}
int proc_seteuid(int euid) {
    struct proc *p = proc_current();
    if (!p) return -1;
    if (p->euid != 0 && !(p->caps & CAP_ADMIN) && euid != p->uid && euid != p->euid) return -1;
    p->euid = euid;
    return 0;
}
int proc_setegid(int egid) {
    struct proc *p = proc_current();
    if (!p) return -1;
    if (p->euid != 0 && !(p->caps & CAP_ADMIN) && egid != p->gid && egid != p->egid) return -1;
    p->egid = egid;
    return 0;
}
uint32_t proc_getcaps(void) {
    struct proc *p = proc_current();
    return p ? p->caps : 0;
}
int proc_setcaps(uint32_t caps) {
    struct proc *p = proc_current();
    if (!p) return -1;
    if (p->euid != 0 && !(p->caps & CAP_ADMIN)) return -1;
    p->caps = caps & CAP_ALL;
    return 0;
}
int proc_has_cap(uint32_t cap) {
    struct proc *p = proc_current();
    if (!p) return 0;
    if (p->euid == 0) return 1;
    return (p->caps & cap) != 0;
}
