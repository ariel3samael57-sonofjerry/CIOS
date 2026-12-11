#include "kernel/include/kernel.h"

int test_journal_hook(void) {
    journal_hook(0, 0);
    return 0;
}

int main(void) {
    return test_journal_hook();
}
