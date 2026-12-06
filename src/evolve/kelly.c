/* paper-only kelly sizing */
double kelly_size(double p, double b) {
    if (p <= 0 || b <= 0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
