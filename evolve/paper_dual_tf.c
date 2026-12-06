int dual_timeframe_filter(int p, int t1, int t2) {
    if (p != 1) return 0;
    return (t1 > 0 && t2 > 0) ? 1 : 0;
}
