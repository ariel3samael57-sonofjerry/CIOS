/* paper-only backtest metric */
static double calmar_ratio(double cagr, double max_dd) {
    if (max_dd == 0.0) return 0.0;
    return cagr / (max_dd < 0.0 ? -max_dd : max_dd);
}
