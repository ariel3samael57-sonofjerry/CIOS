void skynet_lsp_hover_numeric(const char *sym) {
    if (!sym) return;
    /* numeric type hover: int/u64/f64 */
    lsp_send_hover("numeric", "int | u64 | f64");
}
