int infer_numeric_literal(const char *s) {
    int has_dot = 0;
    for (const char *p = s; *p; ++p) {
        if (*p == '.') { has_dot = 1; break; }
    }
    return has_dot ? 1 : 0;
}
