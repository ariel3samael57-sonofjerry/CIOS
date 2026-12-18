#include <stddef.h>

int seal_lsp_complete(const char *prefix, char *out, size_t outsz) {
    if (!prefix || !out || outsz < 1) return 0;
    out[0] = '\0';
    return 0;
}
