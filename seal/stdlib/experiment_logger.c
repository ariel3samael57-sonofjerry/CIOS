#include <stdint.h>

void seal_log_experiment(const char *name, uint64_t value) {
    (void)name;
    (void)value;
    /* freestanding stub: write to kernel log ring */
}
