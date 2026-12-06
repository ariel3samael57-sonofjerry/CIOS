#include <stdint.h>

/* paper-only: historical vol adjusted sizing, no live */
double paper_vol_size(double hist_vol, double base_size) {
    if (hist_vol <= 0.0) return base_size;
    return base_size / hist_vol;
}
