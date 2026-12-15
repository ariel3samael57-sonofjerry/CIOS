/* paper-only dual-timeframe filter */
int dual_tf_filter(int short_ma, int long_ma) {
    if (short_ma <= 0 || long_ma <= 0) return 0;
    return short_ma > long_ma;
}
