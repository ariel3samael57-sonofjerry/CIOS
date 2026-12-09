double kraken_paper_equity(double *px, double *pos, size_t n, double fee, double slip) {
    double eq = 1.0;
    for (size_t i = 1; i < n; ++i) {
        double ret = (px[i] - px[i-1]) / px[i-1];
        double cost = fee + slip * (pos[i] != pos[i-1] ? 1.0 : 0.0);
        eq *= 1.0 + ret * pos[i-1] - cost;
    }
    return eq;
}
