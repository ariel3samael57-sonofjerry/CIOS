#include <stdint.h>

double cios_partial_fill_slip(double req, double filled, double vol) {
    if (filled <= 0.0 || req <= 0.0) return vol;
    double ratio = filled / req;
    if (ratio > 1.0) ratio = 1.0;
    return vol * (1.0 - ratio);
}
