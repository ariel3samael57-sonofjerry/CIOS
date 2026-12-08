int keltner_breakout(double price, double upper, double lower) {
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
