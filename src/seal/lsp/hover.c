#include <stddef.h>

/* SEAL LSP hover stub */
const char *seal_lsp_hover(const char *uri, size_t line, size_t col) {
    (void)uri; (void)line; (void)col;
    return NULL;
}
#include <stdint.h>

int lsp_hover_provider(const char *uri, uint32_t line, uint32_t col, char *out, uint32_t out_len) {
    if (!uri || !out || out_len < 1) return -1;
    const char *msg = "SEAL hover: no info";
    uint32_t i = 0;
    while (msg[i] && i < out_len-1) { out[i] = msg[i]; i++; }
    out[i] = 0;
    return 0;
}
