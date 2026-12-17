#include "lsp.h"

int lsp_hover_recon(const char *uri, int line, int col, char *out, size_t cap) {
    if (!uri || !out || cap == 0) return 0;
    const char *msg = "Recon hover: no data";
    size_t n = 0;
    while (msg[n] && n < cap-1) { out[n] = msg[n]; n++; }
    out[n] = 0;
    return 1;
}
void lsp_hover_provider_recon(void) {
	/* stub */
}
