int seal_format_source(const char *in, char *out, int len) {
    int i = 0;
    while (i < len && in[i]) {
        out[i] = in[i];
        i++;
    }
    out[i] = 0;
    return i;
}
