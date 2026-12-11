#include <stdbool.h>

/* paper/testnet only; no mainnet, no keys, no live */
bool paper_kraken_vwap_deviation_alert(double vwap, double price, double thr) {
    if (thr <= 0.0 || vwap == 0.0) return false;
    double dev = (price - vwap) / vwap;
    if (dev < 0.0) dev = -dev;
    return dev > thr;
}
