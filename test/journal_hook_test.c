#include "seal.h"

int test_journal_hook(void) {
    seal_log(JOURNAL, "hook test");
    return 0;
}

int main(void) {
    return test_journal_hook();
}
