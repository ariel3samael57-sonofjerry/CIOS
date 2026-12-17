#include <stdint.h>

uint64_t seal_dataset_version(const char *name, uint64_t base) {
    uint64_t v = base;
    for (const char *p = name; *p; ++p) v = v * 31 + (uint8_t)*p;
    return v;
}
#include <stdint.h>

uint32_t seal_dataset_version(void) {
    return 1;
}
