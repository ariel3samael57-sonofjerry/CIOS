int ichimoku_cloud_filter(const int *high, const int *low, const int *close, int n) {
    if (n < 52) return 0;
    int tenkan = (high[n-9] + low[n-9]) / 2;
    int kijun = (high[n-26] + low[n-26]) / 2;
    int spanb = (high[n-52] + low[n-52]) / 2;
    return (close[n-1] > tenkan && close[n-1] > kijun && close[n-1] > spanb) ? 1 : 0;
}
