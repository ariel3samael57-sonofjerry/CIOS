// paper backtest: volatility breakout ETH/USDT
int vol_breakout_backtest(void) {
    // fake paper vectors only
    double prices[4] = {2000.0, 2050.0, 2100.0, 2080.0};
    double vol = 0.02; // threshold
    return (prices[3] - prices[0]) > (prices[0] * vol) ? 1 : 0;
}
