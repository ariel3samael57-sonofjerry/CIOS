#include <stddef.h>

/* paper-only order-book imbalance feature extractor for evolve */
double orderbook_imbalance(const double *bids, const double *asks, size_t len) {
    double imb = 0.0;
    for (size_t i = 0; i < len; ++i) {
        imb += bids[i] - asks[i];
    }
    return imb;
}
