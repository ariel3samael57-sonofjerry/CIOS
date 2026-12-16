void seal_journal_syscall(int op, void *arg) {
    if (op == 1) {
        *(volatile int *)arg = 0;
    }
}
