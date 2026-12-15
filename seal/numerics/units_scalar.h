/* units-tagged scalar (paper only) */
typedef struct {
    double v;
    unsigned long long u;
} units_scalar;

static inline units_scalar units_make(double v, unsigned long long u) {
    units_scalar s = {v, u};
    return s;
}
