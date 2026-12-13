static int macd_hist_filter(double macd, double sig) {
    double h = macd - sig;
    return h > 0.0 && h < 0.5;
}
