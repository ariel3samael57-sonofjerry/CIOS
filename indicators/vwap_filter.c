/* paper-only VWAP filter for backtests */
double vwap_filter(double price, double vol, double *sum_pv, double *sum_v) {
    if (vol <= 0) return *sum_pv / *sum_v;
    *sum_pv += price * vol;
    *sum_v += vol;
    return *sum_pv / *sum_v;
}
