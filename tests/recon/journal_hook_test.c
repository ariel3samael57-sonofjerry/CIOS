#include "recon.h"

int test_journal_hook(void) {
    journal_t j = {0};
    hook_t h = recon_journal_hook(&j);
    if (!h.valid) return 1;
    return 0;
}

int main(void) {
    return test_journal_hook();
}
