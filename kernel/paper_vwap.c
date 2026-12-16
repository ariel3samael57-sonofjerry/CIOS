double vwap_paper(double *prices, double *vols, int n) {
    double tp = 0, tv = 0;
    for (int i = 0; i < n; i++) {
        tp += prices[i] * vols[i];
        tv += vols[i];
    }
    return tv > 0 ? tp / tv : 0;
}
