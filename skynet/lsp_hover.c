void skynet_lsp_hover(const char *tag, const char *unit) {
    if (tag && unit && *tag == 'u') {
        /* hover unit-tagged var */
    }
}
void lsp_hover_type_err(const char *sym) {
    if (!sym) return;
    /* TODO: query type error via cios-model fallback */
}
