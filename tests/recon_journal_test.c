/* Recon unit test: journal syscall stub */
int test_journal_syscall_stub(void) {
    extern int journal_syscall(void);
    return journal_syscall() == 0 ? 0 : 1;
}
