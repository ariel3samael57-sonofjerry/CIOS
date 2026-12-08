/* per-signal expectancy for honesty eval */
double signal_expectancy(double p, double aw, double al) {
    if (p < 0.0 || p > 1.0) return 0.0;
    return p * aw - (1.0 - p) * al;
}
