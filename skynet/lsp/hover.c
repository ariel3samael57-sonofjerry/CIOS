#include <stddef.h>

void skynet_lsp_hover(const char *uri, int line, int col) {
    (void)uri; (void)line; (void)col;
    /* LSP hover stub */
}
/* LSP hover doc support stub for Skynet */
const char *skynet_lsp_hover_doc(const char *symbol) {
    (void)symbol;
    return NULL;
}
#include <stddef.h>

/* minimal LSP hover stub for Skynet keywords */
const char *skynet_lsp_hover(const char *kw) {
    (void)kw;
    return NULL;
}
#include "lsp.h"

void skynet_lsp_hover(const char *uri, uint32_t line, uint32_t col) {
    (void)uri; (void)line; (void)col;
}
