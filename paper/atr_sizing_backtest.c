#include <stdint.h>

static double atr_position_size(double atr, double risk_pct, double price) {
    if (atr <= 0.0 || price <= 0.0 || risk_pct <= 0.0) return 0.0;
    double risk_per_unit = atr * 1.5;
    return (risk_pct * price) / risk_per_unit;
}

int main(void) {
    double atr = 2.5;
    double risk = 0.01;
    double price = 100.0;
    double size = atr_position_size(atr, risk, price);
    if (size > 0.0) {
        return 0;
    }
    return 1;
}
