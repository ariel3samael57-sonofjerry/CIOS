bool test_kelly_fractional(void) {
    double p = 0.6, q = 0.4, b = 1.0;
    double k = p - (q / b);
    double f = k * 0.5;
    return (f > 0.099) && (f < 0.101);
}
