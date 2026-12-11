#include <stdbool.h>

bool kraken_rsi_divergence_filter(double rsi, double price, double prev_rsi, double prev_price) {
    if (rsi < 30.0 && price > prev_price && rsi < prev_rsi) return false;
    if (rsi > 70.0 && price < prev_price && rsi > prev_rsi) return false;
    return true;
}
