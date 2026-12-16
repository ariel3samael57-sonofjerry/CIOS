#include <stddef.h>

void seal_journal_log(const char *msg, size_t len) {
    if (!msg || !len) return;
    volatile char *j = (volatile char *)0x4000;
    for (size_t i = 0; i < len; i++) *j = msg[i];
}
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
