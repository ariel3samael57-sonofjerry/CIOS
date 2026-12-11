int mfi_divergence_check(double mfi, double price, double prev_mfi, double prev_price) {
    if (mfi > 70 && price < prev_price) return 1;
    if (mfi < 30 && price > prev_price) return -1;
    return 0;
}
