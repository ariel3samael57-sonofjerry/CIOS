#include "kernel/include/journal.h"

int main(void) {
    struct seal_journal j = {0};
    seal_journal_init(&j);
    seal_journal_hook(&j, 1);
    return seal_journal_commit(&j) == 0 ? 0 : 1;
}
