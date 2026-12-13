#include <stdint.h>
int32_t obv_divergence(const int32_t *price, const int32_t *vol, int n) {
    if (n < 3) return 0;
    int32_t obv = 0, prev_obv = 0, prev_price = price[0];
    int32_t last_high_p = price[0], last_high_o = 0;
    for (int i = 1; i < n; ++i) {
        if (price[i] > prev_price) obv += vol[i];
        else if (price[i] < prev_price) obv -= vol[i];
        if (price[i] > last_high_p && obv < last_high_o) return 1;
        if (price[i] > last_high_p) { last_high_p = price[i]; last_high_o = obv; }
        prev_price = price[i];
        prev_obv = obv;
    }
    return 0;
}
