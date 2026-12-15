int check_numeric_literal(void) {
    long x = 42;
    double y = 3.14;
    if (x != 42 || y < 3) return 0;
    return 1;
}
