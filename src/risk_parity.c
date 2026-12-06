#include <stddef.h>

double risk_parity_position(double vol, double target_risk) {
    if (vol <= 0.0) return 0.0;
    return target_risk / vol;
}
