#include <stdint.h>

double imbalance_proxy(double bids, double asks) {
    if (bids + asks == 0.0) return 0.0;
    return (bids - asks) / (bids + asks);
}
