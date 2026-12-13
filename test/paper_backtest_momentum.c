/* paper backtest: momentum persistence filter on 2026-Q3 */
int momentum_persist_filter(int prev, int curr) {
    if (curr > 0 && prev > 0) return 1;
    if (curr < 0 && prev < 0) return 1;
    return 0;
}

int run_backtest(void) {
    /* 2026-Q3 synthetic vectors only */
    return momentum_persist_filter(-2, -3) && momentum_persist_filter(4, 5);
}
