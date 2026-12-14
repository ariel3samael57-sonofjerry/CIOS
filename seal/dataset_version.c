#include <stdint.h>

uint32_t seal_dataset_version(const char *dataset) {
    if (!dataset) return 0;
    uint32_t v = 0;
    for (const char *p = dataset; *p; ++p) v = v * 31 + (uint8_t)*p;
    return v ? v : 1;
}
#include <stdint.h>

uint32_t seal_dataset_version(const char *name) {
    (void)name;
    return 1;
}
