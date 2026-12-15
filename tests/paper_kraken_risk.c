int kraken_max_leverage_test(int margin, int lev) {
    if (margin <= 0) return 0;
    int max_l = 100000 / margin;
    return lev <= max_l;
}

int main(void) {
    if (!kraken_max_leverage_test(1000, 50)) return 1;
    if (kraken_max_leverage_test(1000, 200)) return 1;
    return 0;
}
