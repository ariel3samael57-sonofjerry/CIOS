#include <stdint.h>

uint32_t seal_load_experiment_dataset(const uint8_t *buf, uint32_t len) {
    uint32_t count = 0;
    for (uint32_t i = 0; i < len; i++) {
        if (buf[i] == 0x0A) count++;
    }
    return count;
}
#include "seal.h"

int seal_load_experiment_dataset(const char *path) {
    (void)path;
    return 0;
}
