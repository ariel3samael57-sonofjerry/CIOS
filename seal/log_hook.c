#include <stddef.h>

void seal_log_hook(const char *msg, size_t len) {
    if (msg && len > 0) {
        (void)msg;
    }
}
#include "journal.h"

void seal_log_hook(const char *msg) {
    if (msg) journal_append(msg);
}
