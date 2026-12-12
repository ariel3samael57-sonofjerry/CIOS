#include <stdint.h>

double cios_paper_vol_size(double base, double vol) {
    if (vol <= 0.0) return base;
    double adj = base / vol;
    if (adj < 0.0) adj = 0.0;
    return adj;
}
