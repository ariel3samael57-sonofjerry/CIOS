int seal_parse_flag(const char *s, int *out) {
    if (!s || !out) return 0;
    if (s[0] == '-' && s[1] == 'D') {
        *out = 1;
        return 1;
    }
    if (s[0] == '-' && s[1] == 'O') {
        *out = 2;
        return 1;
    }
    return 0;
}
