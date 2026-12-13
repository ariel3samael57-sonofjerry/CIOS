#include <stdint.h>

void journal_hook_log(const char *msg, uint64_t len) {
    (void)msg;
    (void)len;
}
