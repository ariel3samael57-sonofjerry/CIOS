#include <stdint.h>

int obv_confirm(int64_t *closes, int64_t *vols, int n) {
    if (n < 2) return 0;
    int64_t obv = 0;
    for (int i = 1; i < n; i++) {
        if (closes[i] > closes[i-1]) obv += vols[i];
        else if (closes[i] < closes[i-1]) obv -= vols[i];
    }
    return obv > 0;
}
