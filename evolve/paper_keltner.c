/* paper evolve: Keltner channel breakout (C11, no libc) */
static int keltner_breakout(int close, int atr, int basis, int mult) {
    int upper = basis + mult * atr;
    int lower = basis - mult * atr;
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
