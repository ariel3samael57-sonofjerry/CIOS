double stoch_rsi_crossover(double rsi_k, double rsi_d, double prev_k, double prev_d) {
    if (rsi_k > rsi_d && prev_k <= prev_d) return 1.0;
double stoch_rsi_crossover(const double *rsi, size_t len, double k, double d) {
    if (len < 14) return 0.0;
    double min_r = rsi[len-14], max_r = rsi[len-14];
    for (size_t i = len-13; i < len; ++i) {
        if (rsi[i] < min_r) min_r = rsi[i];
        if (rsi[i] > max_r) max_r = rsi[i];
    }
    double stoch = (max_r > min_r) ? (rsi[len-1] - min_r) / (max_r - min_r) * 100.0 : 50.0;
    double signal = stoch * k + d * 50.0; /* simple crossover proxy */
    return (stoch > signal) ? 1.0 : -1.0;
}

double stoch_rsi_crossover(double rsi[], int len, int period) {
    if (len < period) return 0.0;
    double min_r = rsi[len-1], max_r = rsi[len-1];
    for (int i = len-period; i < len; i++) {
        if (rsi[i] < min_r) min_r = rsi[i];
        if (rsi[i] > max_r) max_r = rsi[i];
    }
    double stoch = (max_r > min_r) ? (rsi[len-1] - min_r) / (max_r - min_r) : 0.5;
    return (stoch > 0.8) ? 1.0 : (stoch < 0.2) ? -1.0 : 0.0;
}

    if (rsi_k < rsi_d && prev_k >= prev_d) return -1.0;
    return 0.0;
}
