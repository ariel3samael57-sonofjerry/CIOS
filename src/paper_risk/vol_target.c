#include <stdint.h>

/* paper-only; no mainnet, no keys */
double cios_paper_position_size(double target_vol, double realized_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    double scale = target_vol / realized_vol;
    if (scale < 0.0) scale = 0.0;
    if (scale > 2.0) scale = 2.0;
    return equity * scale;
}
