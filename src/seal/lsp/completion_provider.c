#include <stdint.h>

int seal_lsp_complete(const char *prefix, char *out, size_t max) {
    if (!prefix || !out || max == 0) return 0;
    out[0] = '\0';
    return 0;
}
