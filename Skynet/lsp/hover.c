#include "skynet_lsp.h"

int skynet_lsp_hover_provider(const char *ident, char *out, size_t len) {
    if (!ident || !out) return 0;
    return snprintf(out, len, "Skynet identifier: %s", ident) > 0;
}
