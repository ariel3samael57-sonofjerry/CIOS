#include <stdint.h>

double cios_slippage(double price, double qty) {
    if (qty <= 0.0) return price;
    double impact = (qty / 10000.0) * 0.0005;
    if (impact > 0.02) impact = 0.02;
    return price * (1.0 + impact);
}
