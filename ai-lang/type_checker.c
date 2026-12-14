int check_numeric_literal(const char *lit) {
    if (!lit || !*lit) return 0;
    if (*lit == '0' && lit[1] == 'x') return 1;
    while (*lit) {
        if (*lit < '0' || *lit > '9') return 0;
        lit++;
    }
    return 1;
}
