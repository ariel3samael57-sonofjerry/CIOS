#include "kernel/include/journal.h"

int test_skynet_m0_journal_hook(void) {
    journal_hook_t h = kernel_journal_get_hook();
    return h != 0 ? 0 : 1;
}
