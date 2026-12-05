#include "cios/kernel.h"

void skynet_journal_hook(const char *event, uint64_t seq) {
    if (event && seq) {
        kernel_journal_append(event, seq);
    }
}
