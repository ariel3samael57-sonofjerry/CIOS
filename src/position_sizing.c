/* paper only */
double kelly_fraction(double p, double q, double b) {
    if (p + q != 1.0 || b <= 0.0) return 0.0;
    double f = p - (q / b);
    return f > 0.0 ? f * 0.5 : 0.0; /* half-Kelly */
}
