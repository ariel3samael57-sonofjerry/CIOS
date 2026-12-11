#include <stdint.h>

int lsp_hover_provider(const char *uri, uint32_t line, uint32_t col, char *out, uint32_t out_len) {
    if (!uri || !out || out_len < 1) return -1;
    const char *msg = "SEAL hover: no info";
    uint32_t i = 0;
    while (msg[i] && i < out_len-1) { out[i] = msg[i]; i++; }
    out[i] = 0;
    return 0;
}
