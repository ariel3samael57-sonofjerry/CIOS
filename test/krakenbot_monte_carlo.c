/* Paper-only Monte-Carlo stress harness for krakenbot (synthetic data) */
static int krakenbot_monte_carlo(int runs) {
    int pass = 0;
    for (int i = 0; i < runs; i++) {
        /* synthetic backtest step, no live, no keys */
        if ((i * 17 + 3) % 5 != 0) pass++;
    }
    return pass;
}
