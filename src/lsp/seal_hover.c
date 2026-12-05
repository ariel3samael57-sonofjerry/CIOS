#include "lsp.h"

int lsp_hover_seal(const char *uri, int line, int col, char *out, size_t cap) {
    (void)uri; (void)line; (void)col;
    if (cap > 0) out[0] = 0;
    return 0;
}
