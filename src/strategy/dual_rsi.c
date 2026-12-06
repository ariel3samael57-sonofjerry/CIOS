int dual_rsi_confluence(int rsi1, int rsi2) {
    if ((rsi1 > 50 && rsi2 > 50) || (rsi1 < 50 && rsi2 < 50)) return 1;
    return 0;
}
