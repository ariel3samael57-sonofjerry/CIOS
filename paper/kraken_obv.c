int obv_confirm_entry(int price_delta, long volume) {
    static long obv = 0;
    if (price_delta > 0) obv += volume;
    else if (price_delta < 0) obv -= volume;
    return (obv > 0) ? 1 : 0;
}
