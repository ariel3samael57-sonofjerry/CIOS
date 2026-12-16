#include <stdbool.h>

bool paper_obv_confirm(double p, double v, double pp, double pobv) {
  double obv = pobv + (p > pp ? v : (p < pp ? -v : 0));
  return obv > pobv;
}

bool paper_strategy_adx_filter(double adx, double threshold) {
    if (adx <= 0.0 || threshold <= 0.0) {
        return false;
    }
    return adx >= threshold;
}
