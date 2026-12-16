#include <stdint.h>
#include <string.h>

uint64_t seal_dataset_version(const char *name) {
    if (!name) return 0;
    uint64_t v = 0x811c9dc5;
    for (size_t i = 0; name[i]; i++) {
        v ^= (uint8_t)name[i];
        v *= 0x01000193;
    }
    return v;
}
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
