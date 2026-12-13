#include "cios_test.h"

static void test_journal_hook(void) {
    int rc = skynet_syscall(SYS_JOURNAL_HOOK, LANG_JOURNAL, 0, 0);
    assert(rc == 0);
}

CIOS_HOST_UNIT(test_journal_hook);
