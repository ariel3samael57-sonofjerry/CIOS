#include <stdint.h>

typedef struct {
    int32_t m;
    int32_t kg;
    int32_t s;
    int32_t K;
    int32_t A;
    int32_t mol;
    int32_t cd;
} seal_dim_t;

seal_dim_t seal_dim_mul(seal_dim_t a, seal_dim_t b) {
    seal_dim_t r;
    r.m = a.m + b.m;
    r.kg = a.kg + b.kg;
    r.s = a.s + b.s;
    r.K = a.K + b.K;
    r.A = a.A + b.A;
    r.mol = a.mol + b.mol;
    r.cd = a.cd + b.cd;
    return r;
}

seal_dim_t seal_dim_div(seal_dim_t a, seal_dim_t b) {
    seal_dim_t r;
    r.m = a.m - b.m;
    r.kg = a.kg - b.kg;
    r.s = a.s - b.s;
    r.K = a.K - b.K;
    r.A = a.A - b.A;
    r.mol = a.mol - b.mol;
    r.cd = a.cd - b.cd;
    return r;
}

int32_t seal_dim_eq(seal_dim_t a, seal_dim_t b) {
    return (a.m == b.m) && (a.kg == b.kg) && (a.s == b.s) &&
           (a.K == b.K) && (a.A == b.A) && (a.mol == b.mol) && (a.cd == b.cd);
}

seal_dim_t seal_dim_pow(seal_dim_t a, int32_t n) {
    seal_dim_t r;
    r.m = a.m * n;
    r.kg = a.kg * n;
    r.s = a.s * n;
    r.K = a.K * n;
    r.A = a.A * n;
    r.mol = a.mol * n;
    r.cd = a.cd * n;
    return r;
}
