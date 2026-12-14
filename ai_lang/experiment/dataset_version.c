#include <stdint.h>

uint64_t dataset_version(const char *name) {
    uint64_t v = 0;
    for (const char *p = name; *p; ++p) v = v * 31 + (uint8_t)*p;
    return v ? v : 1;
}
