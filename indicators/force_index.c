static double force_index(double close, double prev_close, double volume) {
    return (close - prev_close) * volume;
}
