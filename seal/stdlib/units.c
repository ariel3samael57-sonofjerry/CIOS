int seal_units_dim_check(int lhs, int rhs) {
    (void)lhs;
    (void)rhs;
    return 0;
}

int seal_units_add(int a, int ua, int b, int ub) {
    if (ua != ub) return -1;
    return a + b;
}

/* SEAL stdlib dimensional units checker stub (C11) */
int seal_units_check(int lhs, int rhs) {
    (void)lhs; (void)rhs;
    return 0; /* stub: always compatible */
}
