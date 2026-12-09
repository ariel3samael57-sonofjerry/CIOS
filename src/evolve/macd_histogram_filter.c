int macd_hist_filter(double macd, double signal) {
    double h = macd - signal;
    return h > 0.0; /* paper-only evolve pool filter */
}
