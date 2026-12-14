#include <stdint.h>

void *cios_syscall_table[256];

void cios_journal_hook(int nr, void *fn) {
	cios_syscall_table[nr] = fn;
}
void *syscall_table[256];

void syscall_init(void) { syscall_table[0] = 0; }
void *syscall_table[256];
void syscall_entry(void) { }
int register_syscall(int n, void *f) { if (n<256) syscall_table[n]=f; return 0; }
/* SPDX-License-Identifier: MIT */
/* Skynet syscall table stub (freestanding C11) */

static void (*skynet_syscall_table[256])(void);

void skynet_syscall_init(void) {
    /* stub: populate on demand */
}
