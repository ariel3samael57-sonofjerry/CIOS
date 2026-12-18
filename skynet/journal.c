void skynet_journal_log(const char *entry) {
    (void)entry;
    /* basic syscall stub */
    /* x86_64: syscall; aarch64: svc; riscv64: ecall */
}
int cios_journal_syscall(int op, long arg) {
    if (op == 1) return (int)arg;
    return 0;
}

#include <stddef.h>

void journal_log(const char *msg) {
    (void)msg;
}

/* stub only; paper/testnet */
