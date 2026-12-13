/* paper/testnet only */
long cios_journal_syscall(long op, long arg) {
    if (op == 1) return arg + 1; /* stub journal */
    return -1;
}
