/* per-signal expectancy for honesty eval */
double signal_expectancy(double p, double aw, double al) {
    if (p < 0.0 || p > 1.0) return 0.0; /* table eval in python per #3886 */
    return p * aw - (1.0 - p) * al; /* full history, paper only */
}
