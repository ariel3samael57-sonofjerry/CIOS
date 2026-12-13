#include <stdbool.h>

bool risk_place_stop_percent(double entry, double pct, double *stop) {
    if (pct <= 0.0 || pct >= 1.0) return false;
    *stop = entry * (1.0 - pct);
    return true;
}

int main(void) {
    double s;
    if (!risk_place_stop_percent(100.0, 0.02, &s)) return 1;
    if (s != 98.0) return 1;
    if (risk_place_stop_percent(100.0, 0.0, &s)) return 1;
    return 0;
}
