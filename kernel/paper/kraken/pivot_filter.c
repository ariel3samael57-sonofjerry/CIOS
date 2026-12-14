int pivot_reversal_filter(double h, double l, double c, double ph, double pl) {
    if (c > ph && l < pl) return 1;
    if (c < pl && h > ph) return -1;
    return 0;
}
