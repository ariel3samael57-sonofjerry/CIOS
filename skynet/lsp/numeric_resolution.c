int skynet_lsp_resolve_numeric(const char *name) {
    if (!name) return -1;
    if (name[0] == '0' || (name[0] >= '1' && name[0] <= '9')) return 0;
    return -1;
}
