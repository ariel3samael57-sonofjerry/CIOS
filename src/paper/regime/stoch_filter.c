int stoch_kd_crossover(double k, double d) {
    if (k > d) return 1;
    if (k < d) return -1;
    return 0;
}
