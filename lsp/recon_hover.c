#include "lsp.h"

int recon_hover_provider(const char *uri, int line, int col, char *out, size_t cap) {
    if (!uri || !out || cap == 0) return 0;
    const char *msg = "Recon hover: no data";
    size_t len = 0;
    while (msg[len] && len < cap-1) { out[len] = msg[len]; len++; }
    out[len] = 0;
    return 1;
}
