/* paper risk: kelly variant */
double kelly_size(double p, double b) {
    double q = 1.0 - p;
    if (b <= 0.0) return 0.0;
    double f = (b * p - q) / b;
    if (f < 0.0) return 0.0;
    return f;
}
