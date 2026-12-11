#include <stdint.h>

static double roc_filter(double price, double prev_price) {
    if (prev_price == 0.0) return 0.0;
    return (price - prev_price) / prev_price;
}

double paper_evolve_roc(double price, double prev) {
    return roc_filter(price, prev);
}
