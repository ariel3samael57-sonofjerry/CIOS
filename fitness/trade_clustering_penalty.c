double trade_clustering_penalty(double* trades, int n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < n; i++) {
        double d = trades[i] - trades[i-1];
        sum += d * d;
    }
    return sum / (n - 1);
}
