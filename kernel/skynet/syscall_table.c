/* SPDX-License-Identifier: MIT */
/* CIOS Skynet kernel - syscall table stub for M0 */
#include <stdint.h>
#include <stddef.h>

/* Forward declarations for M0 syscall handlers */
extern int64_t sys_yield(void);
extern int64_t sys_exit(int64_t code);
extern int64_t sys_write(int64_t fd, const void *buf, size_t len);
extern int64_t sys_read(int64_t fd, void *buf, size_t len);
extern int64_t sys_spawn(const char *path, char *const argv[], char *const envp[]);
extern int64_t sys_wait(int64_t pid, int64_t *status);
extern int64_t sys_alloc(size_t size, uint64_t flags);
extern int64_t sys_free(void *ptr);
extern int64_t sys_map(void *addr, size_t len, uint64_t prot, uint64_t flags, int64_t fd, int64_t off);
extern int64_t sys_unmap(void *addr, size_t len);

/* Syscall table: index -> handler */
typedef int64_t (*syscall_fn_t)(void);

static const syscall_fn_t syscall_table[] = {
    [0]  = (syscall_fn_t)sys_yield,
    [1]  = (syscall_fn_t)sys_exit,
    [2]  = (syscall_fn_t)sys_write,
    [3]  = (syscall_fn_t)sys_read,
    [4]  = (syscall_fn_t)sys_spawn,
    [5]  = (syscall_fn_t)sys_wait,
    [6]  = (syscall_fn_t)sys_alloc,
    [7]  = (syscall_fn_t)sys_free,
    [8]  = (syscall_fn_t)sys_map,
    [9]  = (syscall_fn_t)sys_unmap,
};

#define SYSCALL_MAX (sizeof(syscall_table) / sizeof(syscall_table[0]))

/* Dispatch a syscall by number; returns -ENOSYS for invalid numbers */
int64_t syscall_dispatch(uint64_t nr, uint64_t a0, uint64_t a1, uint64_t a2,
                         uint64_t a3, uint64_t a4, uint64_t a5)
{
    if (nr >= SYSCALL_MAX || syscall_table[nr] == NULL) {
        return -38; /* -ENOSYS */
    }

    /* Cast through generic function pointer; ABI matches first 6 args in registers */
    typedef int64_t (*syscall_impl_t)(uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t);
    return ((syscall_impl_t)syscall_table[nr])(a0, a1, a2, a3, a4, a5);
}

/* Host-testable unit: verify table bounds and null entries */
#ifdef CIOS_HOST_TEST
#include <assert.h>
#include <stdio.h>

int main(void) {
    assert(SYSCALL_MAX == 10);
    assert(syscall_table[0] != NULL);  /* yield */
    assert(syscall_table[1] != NULL);  /* exit */
    assert(syscall_table[9] != NULL);  /* unmap */
    assert(syscall_dispatch(99, 0,0,0,0,0,0) == -38); /* invalid -> ENOSYS */
    printf("syscall_table: OK\n");
    return 0;
}
#endif
