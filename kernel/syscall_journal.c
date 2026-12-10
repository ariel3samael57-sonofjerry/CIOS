#include <stdint.h>

void __attribute__((weak)) syscall_journal_log(const char *msg, uint64_t len) {
    (void)msg;
    (void)len;
    /* journal entry point */
}
