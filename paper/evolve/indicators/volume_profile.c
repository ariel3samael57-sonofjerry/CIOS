/* paper-only backtest */
static int volume_profile_node_detect(const double *vol, int n) {
    if (!vol || n < 2) return -1;
    int poc = 0;
    for (int i = 1; i < n; ++i) if (vol[i] > vol[poc]) poc = i;
    return poc;
}
