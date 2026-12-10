#include <stdint.h>

/* paper slippage from depth snapshots; historical replay only */
int32_t paper_slippage(const int32_t *depths, int32_t n, int32_t qty) {
    if (!depths || n <= 0 || qty <= 0) return 0;
    int32_t filled = 0;
    int32_t cost = 0;
    for (int32_t i = 0; i < n && filled < qty; ++i) {
        int32_t take = depths[i] < (qty - filled) ? depths[i] : (qty - filled);
        cost += take * (i + 1);
        filled += take;
    }
    return filled >= qty ? cost / qty : 0;
}
