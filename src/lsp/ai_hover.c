#include "lsp.h"

int lsp_hover(const char *uri, int line, int col, char *out, size_t outsz) {
    if (!uri || !out) return -1;
    return snprintf(out, outsz, "AI lang hover at %d:%d", line, col);
}
