#include "../kernel/syscall_journal.h"

int test_syscall_journal_example(void) {
    syscall_journal_init();
    syscall_journal_log(1, 0);
    return 0;
}
