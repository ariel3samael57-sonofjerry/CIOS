/* paper-only ADX slope filter for walk-forward */
double adx_slope_filter(double adx, double slope) {
    if (adx > 25.0 && slope > 0.0) return 1.0;
    return 0.0;
}
