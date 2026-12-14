int obv_divergence(const int *price, const int *vol, int n) {
    if (n < 2) return 0;
    long obv = 0, prev_obv = 0;
    int prev_p = price[0];
    for (int i = 1; i < n; ++i) {
        if (price[i] > prev_p) obv += vol[i];
        else if (price[i] < prev_p) obv -= vol[i];
        if ((price[i] > prev_p && obv < prev_obv) ||
            (price[i] < prev_p && obv > prev_obv)) return 1;
        prev_p = price[i];
        prev_obv = obv;
    }
    return 0;
}
