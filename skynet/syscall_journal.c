/* syscall table entry: journal write */
static int sys_journal_write(const char *buf, size_t len) {
    return journal_append(buf, len);
}

SYSCALL_DEFINE(SYS_JOURNAL_WRITE, sys_journal_write);
