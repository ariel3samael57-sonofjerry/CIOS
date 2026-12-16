#include <stdbool.h>

static bool slippage_under_volume(double vol, double* out) {
    if (vol <= 0.0) return false;
    *out = vol * 0.001;
    return true;
}

int main(void) {
    double s;
    if (!slippage_under_volume(1000.0, &s)) return 1;
    if (s < 0.9 || s > 1.1) return 1;
    if (slippage_under_volume(0.0, &s)) return 1;
    return 0;
}
