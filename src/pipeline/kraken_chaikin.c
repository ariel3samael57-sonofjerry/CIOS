/* Paper-only: testnet indicator, no mainnet/keys */
#include <stddef.h>

double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *vol, size_t n) {
    if (!high || !low || !close || !vol || n == 0) return 0.0;
    /* stub: CMF = sum(((close-low)-(high-close))/(high-low)*vol) / sum(vol) */
    return 0.0;
}
