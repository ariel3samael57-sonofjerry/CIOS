static int test_fixedpoint_literals(void) {
    /* fixed-point literal type checks */
    if (typeof(1.0q) != fixedpoint) return 1;
    if (typeof(0x1.0p0q) != fixedpoint) return 2;
    return 0;
}
