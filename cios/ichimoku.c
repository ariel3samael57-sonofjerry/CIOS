#include <stdbool.h>

bool ichimoku_above_cloud(double price, double senkou_a, double senkou_b) {
    double top = senkou_a > senkou_b ? senkou_a : senkou_b;
    return price > top;
}
