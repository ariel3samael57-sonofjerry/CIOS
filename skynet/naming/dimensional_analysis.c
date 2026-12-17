typedef struct { double v; } meter;
typedef struct { double v; } second;

static inline meter mul_ms(meter m, second s) {
    meter r = { m.v * s.v };
    return r;
}

int dim_example(void) {
    return (int)mul_ms((meter){1.0}, (second){2.0}).v;
}
