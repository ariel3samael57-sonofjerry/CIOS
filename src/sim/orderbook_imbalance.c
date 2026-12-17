#include <stdint.h>

/* paper-only order book imbalance simulator */
double cios_ob_imbalance(uint64_t bid_qty, uint64_t ask_qty) {
    if (bid_qty == 0 && ask_qty == 0) return 0.0;
    return ((double)bid_qty - (double)ask_qty) /
           ((double)bid_qty + (double)ask_qty);
}
