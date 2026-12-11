int pivot_breakout(int close, int prev_high, int prev_low) {
    if (close > prev_high) return 1;
    if (close < prev_low) return -1;
    return 0;
}
