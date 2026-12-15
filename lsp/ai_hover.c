int ai_lsp_hover(const char *sym, char *out, int cap) {
    if (!sym || !out || cap < 1) return 0;
    int n = 0;
    while (sym[n] && n < cap-1) { out[n] = sym[n]; n++; }
    out[n] = 0;
    return n > 0;
}
