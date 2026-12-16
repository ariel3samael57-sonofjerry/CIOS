#include <stdbool.h>

bool supertrend(double *high, double *low, double *close, int n, double mult, double *trend, int len) {
    if (!high || !low || !close || !trend || n < 1 || len < n) return false;
    double atr = 0.0;
    for (int i = 1; i < n; i++) {
        double tr = high[i] - low[i];
        if (high[i-1] - close[i] > tr) tr = high[i-1] - close[i];
        if (close[i-1] - low[i] > tr) tr = close[i-1] - low[i];
        atr += tr;
    }
    atr /= (n - 1);
    double up = (high[n-1] + low[n-1]) / 2 - mult * atr;
    double dn = (high[n-1] + low[n-1]) / 2 + mult * atr;
    trend[0] = close[n-1] > up ? dn : up;
    return true;
}
