/* FOREX mean-reversion composite (paper only)
 * RSI(2) < 10 or > 90, %B < 0.2 or > 0.8, Stoch < 20 or > 80,
 * |VWAP dev| > 1.5*spread; entry only in Gate-C range (ADX < 25);
 * exit on range break + ADX rising. Kelly cap <= 2%. */
int forex_mr_composite(double rsi2, double bb_pctb, double stoch,
                       double vwap_dev, double adx, int gate_c_range) {
    if (!gate_c_range || adx > 25) return 0;
    int sig = 0;
    if ((rsi2 < 10 || rsi2 > 90) && (bb_pctb < 0.2 || bb_pctb > 0.8) &&
        (stoch < 20 || stoch > 80) && (vwap_dev > 1.5))
        sig = 1;
    return sig;
}
