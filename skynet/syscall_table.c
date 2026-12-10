/* SPDX-License-Identifier: MIT */
/* Skynet syscall table stub (freestanding C11) */

static void (*skynet_syscall_table[256])(void);

void skynet_syscall_init(void) {
    /* stub: populate on demand */
}
