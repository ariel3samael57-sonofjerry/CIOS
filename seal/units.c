double seal_units_convert(double v, double factor) {
    if (factor == 0.0) return 0.0;
    return v * factor;
}

typedef struct { int dim; } unit_t;
int check_dim(unit_t a, unit_t b) { return a.dim == b.dim; }
double seal_convert(double v, uint32_t dim_from, uint32_t dim_to) {
    if (dim_from == dim_to) return v;
    if (dim_from == 1 && dim_to == 2) return v * 3.28084;
    if (dim_from == 2 && dim_to == 1) return v / 3.28084;
    return 0.0;
}

