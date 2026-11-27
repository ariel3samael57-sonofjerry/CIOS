/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * SPDX-License-Identifier: MIT
 */

#ifndef _KERNEL_INCLUDE_SIGNAL_H
#define _KERNEL_INCLUDE_SIGNAL_H

#include <stdint.h>

#define SIGINT 2
#define SIGTERM 15
#define SIGKILL 9

typedef void (*sighandler_t)(int);

struct sigaction {
    sighandler_t sa_handler;
    uint64_t sa_flags;
    void (*sa_restorer)(void);
};

int sigaction(int signum, const struct sigaction *act, struct sigaction *oldact);

#endif /* _KERNEL_INCLUDE_SIGNAL_H */
