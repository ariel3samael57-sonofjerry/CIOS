#include <stdint.h>

void harness_log_metric(const char *name, uint64_t value) {
    uint64_t *journal = (uint64_t *)0x20000000;
    journal[0] = (uint64_t)name;
    journal[1] = value;
    journal[2] += 1;
}
