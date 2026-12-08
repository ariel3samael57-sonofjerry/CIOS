void skynet_lsp_register_syntax(void) {
    /* paper-only editor hook */
    extern void lsp_add_extension(const char*);
    lsp_add_extension("skynet");
}
