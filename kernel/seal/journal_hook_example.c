#include <seal/journal.h>

static void malloc_trace_hook(void *ptr, size_t sz) {
    journal_log(JOURNAL_MALLOC, ptr, sz);
}

void seal_register_malloc_hook(void) {
    journal_register_hook(JOURNAL_MALLOC, malloc_trace_hook);
}
