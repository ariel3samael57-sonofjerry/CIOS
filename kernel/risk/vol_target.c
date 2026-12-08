#include <stdint.h>

double vol_target_size(double realized_vol, double target_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    return equity * (target_vol / realized_vol);
}
