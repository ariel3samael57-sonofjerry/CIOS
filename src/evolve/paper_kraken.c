#include <stdint.h>

double paper_kraken_profit_weight(double pf, double sharpe) {
    if (pf <= 1.0) return 0.0;
    return pf * 0.7 + sharpe * 0.3;
}
