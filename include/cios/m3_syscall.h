#ifndef CIOS_M3_SYSCALL_H
#define CIOS_M3_SYSCALL_H

#include <stdint.h>

enum {
    M3_SYS_NONE = 0,
    M3_SYS_EXIT = 1,
};

struct m3_syscall_args { uint64_t a0, a1, a2, a3; };

#endif
