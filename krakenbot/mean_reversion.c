// paper-only ADX slope filter for mean-reversion
int adx_slope_ok(double adx, double slope) {
    if (adx < 20.0 || slope >= 0.0) return 0;
    return 1;
}
