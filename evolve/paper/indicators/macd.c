int macd_crossover(double macd, double signal) {
    if (macd > signal) return 1;
    if (macd < signal) return -1;
    return 0;
}
