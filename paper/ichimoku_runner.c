int ichimoku_filter(double close, double tenkan, double kijun, double span_a, double span_b) {
    if (close > tenkan && close > kijun && close > span_a && close > span_b) return 1;
    return 0;
}

void run_multi_symbol_paper(const double *closes, int n) {
    for (int i = 0; i < n; i++) {
        if (ichimoku_filter(closes[i], closes[i]-1, closes[i]-2, closes[i]-3, closes[i]-4)) {
            /* paper signal */
        }
    }
}
