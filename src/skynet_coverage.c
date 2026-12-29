#include "skynet_coverage.h"

int skynet_coverage_report(const uint8_t *code, size_t size, uint64_t *bitmap) {
    if (!code || !bitmap) {
        return -1;
    }

    uint64_t mask = 0;
    for (size_t i = 0; i < size; ++i) {
        uint8_t op = code[i];
        if (op < 64) {
            mask |= (uint64_t)1 << op;
        }
    }

    *bitmap = mask;
    return 0;
}
