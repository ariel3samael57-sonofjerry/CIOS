double vwap_sim(const double *prices, const double *vols, int n) {
    double sum_pv = 0.0, sum_v = 0.0;
    for (int i = 0; i < n; i++) {
        sum_pv += prices[i] * vols[i];
        sum_v += vols[i];
    }
    return sum_v > 0.0 ? sum_pv / sum_v : 0.0;
}
