static double kraken_atr_percent(double high, double low, double close, double prev_close) {
    double tr = (high - low > close - prev_close ? high - low : close - prev_close);
    if (close == 0) return 0;
    return (tr / close) * 100.0;
}
