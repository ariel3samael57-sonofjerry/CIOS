#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double volume;
} CiosBar;

typedef struct {
    double obv;
    bool bullish_div;
    bool bearish_div;
} CiosObvResult;

CiosObvResult cios_obv_divergence(const CiosBar *bars, int n, int lookback) {
    CiosObvResult res = {0.0, false, false};
    if (n < lookback || lookback < 2) return res;

    double obv = 0.0;
    for (int i = 0; i < n; i++) {
        if (i > 0) {
            if (bars[i].price > bars[i-1].price) obv += bars[i].volume;
            else if (bars[i].price < bars[i-1].price) obv -= bars[i].volume;
        }
    }
    res.obv = obv;

    int start = n - lookback;
    double min_price = bars[start].price;
    double max_price = bars[start].price;
    double min_obv = 0.0;
    double max_obv = 0.0;

    double running_obv = 0.0;
    for (int i = 0; i < n; i++) {
        if (i > 0) {
            if (bars[i].price > bars[i-1].price) running_obv += bars[i].volume;
            else if (bars[i].price < bars[i-1].price) running_obv -= bars[i].volume;
        }
        if (i >= start) {
            if (bars[i].price < min_price) min_price = bars[i].price;
            if (bars[i].price > max_price) max_price = bars[i].price;
            if (i == start) { min_obv = running_obv; max_obv = running_obv; }
            else {
                if (running_obv < min_obv) min_obv = running_obv;
                if (running_obv > max_obv) max_obv = running_obv;
            }
        }
    }

    if (min_price < bars[n-1].price && min_obv > running_obv) res.bullish_div = true;
    if (max_price > bars[n-1].price && max_obv < running_obv) res.bearish_div = true;

    return res;
}
