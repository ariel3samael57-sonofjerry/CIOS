#include "lsp.h"

int lsp_hover_ai(const char *uri, int line, int col, char *out, size_t len) {
    if (!uri || !out) return -1;
    return snprintf(out, len, "{\"contents\":\"AI lang hover\"}");
}
