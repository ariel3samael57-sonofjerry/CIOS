typedef struct {
double skynet_convert(double value, double factor) {
    return value * factor;
}

int skynet_dim_check(int d1, int d2) {
    return d1 == d2;
}

    long value;
    int unit;
} dim_t;

static inline dim_t dim_add(dim_t a, dim_t b) {
    if (a.unit != b.unit) return (dim_t){0, -1};
    return (dim_t){a.value + b.value, a.unit};
}

static inline dim_t dim_mul(dim_t a, long scalar) {
    return (dim_t){a.value * scalar, a.unit};
}

int units_calc(int op, long v1, int u1, long v2, int u2, dim_t *out) {
    dim_t a = {v1, u1}, b = {v2, u2};
    if (op == 0) *out = dim_add(a, b);
    else if (op == 1) *out = dim_mul(a, v2);
    else return -1;
    return out->unit >= 0 ? 0 : -1;
}
typedef struct { double v; int dim[7]; } Unit;
Unit unit_mul(Unit a, Unit b) {
  Unit r = {a.v*b.v, {0}};
  for(int i=0;i<7;i++) r.dim[i]=a.dim[i]+b.dim[i];
  return r;
}
