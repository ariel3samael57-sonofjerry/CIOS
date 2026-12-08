int test_fp_literal(void) {
    /* basic host-testable fp literal parse check */
    double v = 1.23;
    return (v > 1.2 && v < 1.3) ? 0 : 1;
}
