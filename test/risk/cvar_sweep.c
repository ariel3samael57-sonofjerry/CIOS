/* paper-only; no mainnet */
static int cvar_sweep(int *lookbacks, int n) {
    for (int i = 0; i < n; i++) {
        /* CVaR surface vs lookback */
        (void)lookbacks[i];
    }
    return 0;
}
