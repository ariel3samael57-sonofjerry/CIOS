#include <stdint.h>

double cios_paper_slippage(double price, int32_t bps) {
    if (bps <= 0) return price;
    double factor = 1.0 + (bps / 10000.0);
    return price * factor;
}
