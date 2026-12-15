int keltner_squeeze(int atr, int upper, int lower) {
    int width = upper - lower;
    if (width < (atr / 2)) return 1;
    return 0;
}
