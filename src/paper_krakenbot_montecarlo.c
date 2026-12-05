/* paper krakenbot equity curve Monte-Carlo (freestanding C11) */
static void mc_equity_curve(const double *rets, int n_rets,
                            double *equity, int n_paths, unsigned *seed) {
    for (int p = 0; p < n_paths; p++) {
        double eq = 1.0;
        equity[p * n_rets] = eq;
        for (int i = 0; i < n_rets; i++) {
            unsigned r = *seed = *seed * 1103515245U + 12345U;
            int idx = (r >> 16) % n_rets;
            eq *= (1.0 + rets[idx]);
            equity[p * n_rets + i + 1] = eq;
        }
    }
}
