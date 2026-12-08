double stoch_crossover(double k, double d) {
    static double prev_k = 0, prev_d = 0;
    int cross = (prev_k <= prev_d && k > d) || (prev_k >= prev_d && k < d);
    prev_k = k; prev_d = d;
    return cross ? (k > d ? 1.0 : -1.0) : 0.0;
}
