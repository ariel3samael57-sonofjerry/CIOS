#include <stddef.h>

static size_t log_count;

void experiment_log(const char *msg, size_t len) {
    if (!msg || !len) return;
    log_count++;
    /* write to serial/console port 0x3f8 (x86) or equivalent */
    for (size_t i = 0; i < len; i++) {
        /* placeholder port write */
        (void)msg[i];
    }
}

size_t experiment_log_count(void) {
    return log_count;
}
