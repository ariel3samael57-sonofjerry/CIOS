void cios_highlight(const char *src, int len) {
    for (int i = 0; i < len; i++) {
        if (src[i] == '/' && src[i+1] == '/') { /* comment */ }
    }
}
