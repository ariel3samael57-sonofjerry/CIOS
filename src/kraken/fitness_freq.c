int kraken_trade_freq(int count, int max) {
    if (count > max) return 0;
    return 100 - (count * 2);
}
