/* paper-only Monte-Carlo seed variation */
int mc_seed_variation(int (*backtest)(unsigned), unsigned seeds[], int n) {
    int pass = 0;
    for (int i = 0; i < n; i++) {
        if (backtest(seeds[i]) == 0) pass++;
    }
    return pass == n; /* all seeds robust */
}
