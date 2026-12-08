/* paper fitness only */
static double corr_adj_size(double base, double corr) {
    if (corr < 0.0) corr = 0.0;
    if (corr > 1.0) corr = 1.0;
    return base * (1.0 - 0.5 * corr);
}
