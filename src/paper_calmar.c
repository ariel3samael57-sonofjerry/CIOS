#include <stdint.h>

/* paper-only Calmar ratio: annualized return / max drawdown */
double paper_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
