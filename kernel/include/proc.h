#pragma once
#include <stdint.h>
#include "signal.h"

#define PROC_MAX        16
#define PROC_NAME_LEN   16

enum proc_state {
    PROC_UNUSED = 0,
    PROC_RUNNABLE,
    PROC_RUNNING,
    PROC_SLEEPING,
    PROC_ZOMBIE
};

/* Phase Y capabilities */
#define CAP_ADMIN   (1u << 0)
#define CAP_EVOLVE  (1u << 1)
#define CAP_NET     (1u << 2)
#define CAP_KILL    (1u << 3)
#define CAP_RAWIO   (1u << 4)
#define CAP_ALL     0x1Fu

struct proc {
    int              pid;
    int              ppid;
    enum proc_state  state;
    char             name[PROC_NAME_LEN];
    int              exit_code;
    uint64_t         cr3;
    uint64_t         user_entry;
    uint64_t         user_stack;
    int              pending_sig;  /* 0 or SIG* (legacy single-signal) */
    uint32_t         sig_pending;  /* pending mask, bit (sig-1) */
    uint32_t         sig_blocked;  /* blocked mask, bit (sig-1) */
    int              fg;           /* foreground group helper */
    int              pgid;         /* M5 #157: process group id */
    int              sid;          /* M5 #157: session id (leader pid) */
    void            *wchan;        /* P3: sleep channel (pipe wait) */
    char             cwd[64];      /* Q3: process cwd (absolute, no lead /) */
    int              uid;          /* Phase Y: real uid */
    int              gid;          /* real gid */
    int              euid;         /* effective uid: permission checks use this */
    int              egid;         /* effective gid */
    uint32_t         caps;
    struct sigaction sig_actions[NSIG]; /* per-signal dispositions */
};

void proc_init(void);
struct proc *proc_current(void);
struct proc *proc_find(int pid);
int  proc_spawn(const char *name);
int  proc_fork(void);
int  proc_wait(int *status);
int  proc_exec(const char *path);  /* replace image of current proc */
int  proc_exec_args(const char *path, const char *args); /* Phase AF */
void proc_exit(int code);
int  proc_getpid(void);
int  proc_getppid(void);
int  proc_setpgid(int pid, int pgid); /* M5 #157: 0 pid = self, 0 pgid = pid */
int  proc_getpgid(int pid);           /* M5 #157: 0 = self, -1 if no such pid */
int  proc_setsid(void);               /* M5 #157: new session, returns sid or -1 */
int  proc_getsid(int pid);            /* M5 #157: 0 = self, -1 if no such pid */
int  proc_pgrp_exists(int pgid);      /* M5 #157: group exists in our session? */
void proc_signal_pgrp(int pgid, int sig); /* M5 #157: signal every member */
void proc_report(void);
void proc_set_current(int pid);
void proc_set_cr3(struct proc *p, uint64_t cr3);
uint64_t proc_kernel_cr3(void);
void proc_signal(int pid, int sig);
/* #125: per-process signal masks (bit (sig-1) in a sigset_t), current proc. */
uint32_t proc_sig_pending_mask(void);
uint32_t proc_sig_blocked_mask(void);
void proc_sig_block(int sig);
void proc_sig_unblock(int sig);
int  proc_sig_is_blocked(int sig);
int  proc_sig_is_pending(int sig);
void proc_set_fg(int pid);
int  proc_fg(void);
void proc_mark_user_enter(void);
void proc_mark_user_leave(void);
void proc_sleep(void *chan);   /* P3 block on channel */
void proc_wakeup(void *chan);  /* P3 wake all on channel */
int  proc_chdir(const char *path);
const char *proc_getcwd(void);
int  proc_getuid(void);
int  proc_getgid(void);
int  proc_setuid(int uid);
int  proc_setgid(int gid);
int  proc_geteuid(void);
int  proc_getegid(void);
int  proc_seteuid(int euid); /* root: any value; else only own uid or euid */
int  proc_setegid(int egid); /* root: any value; else only own gid or egid */
uint32_t proc_getcaps(void);
int  proc_setcaps(uint32_t caps); /* root only */
int  proc_has_cap(uint32_t cap);




/* Saved by enter_user_mode for return_from_user */
extern uint64_t kernel_exit_rsp;
extern uint64_t kernel_exit_rbp;

extern uint64_t kernel_exit_rsp_el1;

extern uint64_t kernel_exit_rsp_rv;
