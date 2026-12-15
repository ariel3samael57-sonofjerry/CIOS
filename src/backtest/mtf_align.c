/* paper-only multi-timeframe alignment */
int mtf_align(int t1, int t2, int t3) {
    if (t1 <= 0 || t2 <= 0 || t3 <= 0) return 0;
    if (t2 % t1 != 0) return 0;
    if (t3 % t2 != 0) return 0;
    return 1;
}
