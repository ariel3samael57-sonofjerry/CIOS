#include "indicators.h"

double elders_force_index(double close, double prev_close, double volume) {
    return (close - prev_close) * volume;
}

int force_index_compute(struct indicator *ind, double *out) {
    *out = elders_force_index(ind->close, ind->prev_close, ind->volume);
    return 0;
}
