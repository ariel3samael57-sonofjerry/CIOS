#include "units.h"

typedef struct {
    double value;
    int dim[7];
} unit_t;

unit_t unit_mul(unit_t a, unit_t b) {
    unit_t r = {a.value * b.value, {0}};
    for (int i = 0; i < 7; i++) r.dim[i] = a.dim[i] + b.dim[i];
    return r;
}
