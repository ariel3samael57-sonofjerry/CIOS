int dual_ma_crossover(int price, int short_ma, int long_ma, int filter) {
    static int prev_short = 0, prev_long = 0;
    int cross_up = (prev_short <= prev_long) && (short_ma > long_ma);
    int cross_down = (prev_short >= prev_long) && (short_ma < long_ma);
    int filtered = (price > filter);
    prev_short = short_ma;
    prev_long = long_ma;
    if (cross_up && filtered) return 1;
    if (cross_down && filtered) return -1;
    return 0;
}
