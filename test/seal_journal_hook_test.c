#include <assert.h>
#include "kernel/include/journal.h"

int main(void) {
    struct seal_journal j = {0};
    seal_journal_init(&j);
    seal_journal_hook(&j, "test");
    assert(j.count == 1);
    return 0;
}
#include <seal.h>

static int hook_called;

static void journal_hook(const char *entry) {
    hook_called = 1;
}

int main(void) {
    seal_register_journal_hook(journal_hook);
    seal_log("test entry");
    return hook_called ? 0 : 1;
}
