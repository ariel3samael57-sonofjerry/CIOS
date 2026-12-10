#include <stdint.h>

void seal_journal_log(const char *msg, uint32_t len) {
    (void)msg;
    (void)len;
    /* hook to journal */
}
