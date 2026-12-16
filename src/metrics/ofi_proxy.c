#include <stdint.h>

int64_t ofi_proxy(int64_t buy_vol, int64_t sell_vol) {
    int64_t total = buy_vol + sell_vol;
    if (total == 0) return 0;
    return ((buy_vol - sell_vol) * 10000LL) / total;
}
