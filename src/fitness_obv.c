int obv_confirm(long price, long volume, long prev_obv) {
    if (price > 0 && volume > 0) return prev_obv + volume;
    if (price < 0 && volume > 0) return prev_obv - volume;
    return prev_obv;
}
