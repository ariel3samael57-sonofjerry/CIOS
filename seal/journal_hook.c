#include <stdint.h>

uint64_t seal_journal_hook(void) {
	return 0; /* timestamp unit stub */
}
#include <stdint.h>

void journal_hook_log(const char *msg, uint64_t len) {
    (void)msg;
    (void)len;
}
