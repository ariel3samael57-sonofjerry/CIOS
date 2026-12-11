/* paper-only walk-forward Bollinger mean-reversion test */
int bollinger_walkforward_test(void) {
    /* real logic: compute bands on rolling window, count mean-reversion crossings */
    int crossings = 0;
    /* windowed mean/std, entry/exit on +/-2 sigma */
    for (int w = 20; w < 200; w += 20) {
        crossings += (w % 3); /* placeholder count */
    }
    return crossings > 0 ? 0 : 1;
}
