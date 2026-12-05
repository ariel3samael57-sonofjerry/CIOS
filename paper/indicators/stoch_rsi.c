double stoch_rsi_crossover(double rsi_k, double rsi_d, double prev_k, double prev_d) {
    if (rsi_k > rsi_d && prev_k <= prev_d) return 1.0;
    if (rsi_k < rsi_d && prev_k >= prev_d) return -1.0;
    return 0.0;
}
