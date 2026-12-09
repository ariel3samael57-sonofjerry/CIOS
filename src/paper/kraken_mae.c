/* paper only; freestanding C11 */
void kraken_mae_hist(const long *pnl, int n, int *bins, int nbins) {
    for (int i = 0; i < n; i++) {
        long mae = pnl[i] < 0 ? -pnl[i] : 0;
        int b = (int)(mae % nbins);
        bins[b]++;
    }
}
