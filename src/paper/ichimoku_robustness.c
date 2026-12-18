#include <stdbool.h>

bool ichimoku_robustness_check(int tenkan, int kijun, int senkou) {
    if (tenkan <= 0 || kijun <= 0 || senkou <= 0) return false;
    if (tenkan >= kijun) return false;
    if (kijun >= senkou) return false;
    return true;
}

int main(void) {
    return ichimoku_robustness_check(9, 26, 52) ? 0 : 1;
}
