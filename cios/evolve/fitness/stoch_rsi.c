#include "cios.h"

double cios_stoch_rsi_variant(const double *closes, size_t len) {
    if (len < 14) return 0.0;
    double rsi = cios_rsi(closes, len);
    double k = cios_stoch_k(rsi, 14);
    return (k + cios_rsi(closes + 1, len - 1)) / 2.0;
}
