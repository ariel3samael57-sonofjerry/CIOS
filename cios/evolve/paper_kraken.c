int paper_kraken_vol_percentile_size(double vol, int is_paper) {
    if (!is_paper) return 0;
    if (vol < 0.2) return 10;
    if (vol < 0.5) return 5;
    return 2;
}
