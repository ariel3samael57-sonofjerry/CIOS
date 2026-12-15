#include "../regime_filter.h"
int main(void) {
    if (regime_adx_strength() < ADX_TREND_THRESHOLD) return 1;
    return 0;
}
