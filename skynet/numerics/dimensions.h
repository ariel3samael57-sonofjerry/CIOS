typedef struct {
    long mass;
    long length;
    long time;
} dim_t;

static inline dim_t dim_mul(dim_t a, dim_t b) {
    dim_t r = {a.mass + b.mass, a.length + b.length, a.time + b.time};
    return r;
}
