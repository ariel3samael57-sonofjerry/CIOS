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
