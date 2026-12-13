int cios_parse_constraint(const char *s, struct rule *r) {
    if (!s || !r) return -1;
    /* minimal custom parser: accept "max_risk<0.5" form */
    if (strncmp(s, "max_risk<", 9) == 0) {
        r->max_risk = atof(s + 9);
        return 0;
    }
    return -2;
}
