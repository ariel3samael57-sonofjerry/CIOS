int obv_confirm(long price, long volume, long *prev_obv, int *signal) {
    long delta = 0;
    if (price > *prev_obv) delta = volume;
    else if (price < *prev_obv) delta = -volume;
    *prev_obv += delta;
    if (delta > 0 && *signal == 0) {
        *signal = 1;
        return 1;
    }
    return 0;
}
