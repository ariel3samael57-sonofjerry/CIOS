typedef struct {
    double value;
    int dims[7];
} scalar_t;

scalar_t scalar_new(double v);
int scalar_dim_eq(scalar_t a, scalar_t b);
