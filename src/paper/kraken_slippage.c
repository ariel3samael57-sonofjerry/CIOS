#include <stdint.h>

double paper_kraken_slippage(double mid, double qty) {
    if (qty <= 0.0) return mid;
    double slip = 0.00005 * qty;
    if (slip > 0.01) slip = 0.01;
    return mid * (1.0 + slip);
}
