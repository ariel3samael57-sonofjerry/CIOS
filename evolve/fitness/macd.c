int macd_crossover(double macd, double signal) {
    static double prev_macd = 0.0;
    static double prev_signal = 0.0;
    int cross = (prev_macd < prev_signal && macd > signal) ||
                (prev_macd > prev_signal && macd < signal);
    prev_macd = macd;
    prev_signal = signal;
    return cross;
}
