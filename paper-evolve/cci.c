static double cci(double tp, double sma_tp, double mean_dev) {
    if (mean_dev == 0.0) return 0.0;
    return (tp - sma_tp) / (0.015 * mean_dev);
}
