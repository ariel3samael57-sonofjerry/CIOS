#include "dim_numeric.h"

DimNum dim_make(double v, int m, int l, int t) {
    DimNum d = {v, {m, l, t, 0, 0, 0, 0}};
    return d;
}

int dim_compatible(DimNum a, DimNum b) {
    for (int i = 0; i < 7; i++) if (a.dims[i] != b.dims[i]) return 0;
    return 1;
}

DimNum dim_add(DimNum a, DimNum b) {
    if (!dim_compatible(a, b)) { DimNum z = {0}; return z; }
    a.value += b.value;
    return a;
}
