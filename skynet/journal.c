int cios_journal_syscall(int op, long arg) {
    if (op == 1) return (int)arg;
    return 0;
}

#include <stddef.h>

void journal_log(const char *msg) {
    (void)msg;
}

/* stub only; paper/testnet */
