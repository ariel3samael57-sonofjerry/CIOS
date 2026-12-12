#include "kernel/include/journal.h"

void skynet_journal_hook(const char *msg) {
    journal_append(JOURNAL_SKynet, msg);
}
