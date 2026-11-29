#pragma once
#include <stdint.h>

/*
 * POSIX signal numbers and sigaction (CIOS dev queue job #125).
 *
 * The header job #124 never landed (its branch is missing from all
 * repos), so this job carries the declarations its masks need:
 * standard signal numbers, sigset_t, and struct sigaction (used by
 * sys_sigaction, #126). Signals are numbered 1..31; masks store one
 * bit per signal, bit (sig - 1), in a 32-bit sigset_t.
 */

#define SIGHUP  1
#define SIGINT  2
#define SIGQUIT 3
#define SIGILL  4
#define SIGTRAP 5
#define SIGABRT 6
#define SIGBUS  7
#define SIGFPE  8
#define SIGKILL 9
#define SIGUSR1 10
#define SIGSEGV 11
#define SIGUSR2 12
#define SIGPIPE 13
#define SIGALRM 14
#define SIGTERM 15
#define SIGSTKFLT 16
#define SIGCHLD 17
#define SIGCONT 18
#define SIGSTOP 19
#define SIGTSTP 20
#define SIGTTIN 21
#define SIGTTOU 22
#define SIGURG 23
#define SIGXCPU 24
#define SIGXFSZ 25
#define SIGVTALRM 26
#define SIGPROF 27
#define SIGWINCH 28
#define SIGIO 29
#define SIGPWR 30
#define SIGSYS 31
#define NSIG 32

/* One bit per signal: bit (sig - 1). */
typedef uint32_t sigset_t;
#define SIGSET_BIT(sig) (1u << ((sig) - 1))

#define SIG_DFL ((void (*)(int))0)
#define SIG_IGN ((void (*)(int))1)
#define SIG_ERR ((void (*)(int))-1)

#define SA_NOCLDSTOP 0x01
#define SA_RESTART   0x02

struct sigaction {
    void (*sa_handler)(int);
    sigset_t sa_mask;
    int sa_flags;
};

/* Saved signal frame for sys_sigreturn (#128): the signal being handled
   and the blocked mask in force when the handler was entered. The
   delivery path (#127) builds this frame on the user stack before
   invoking the handler; sys_sigreturn reads it back and restores the
   mask. */
struct sigframe {
    int sig;
    uint32_t blocked_mask;
};
