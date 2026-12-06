#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t v;
    int scale;
} fx_t;

fx_t fx_make(int64_t v, int scale) {
    fx_t f;
    f.v = v;
    f.scale = scale;
    return f;
}

fx_t fx_add(fx_t a, fx_t b) {
    if (a.scale != b.scale) return fx_make(0, 0);
    return fx_make(a.v + b.v, a.scale);
}

fx_t fx_sub(fx_t a, fx_t b) {
    if (a.scale != b.scale) return fx_make(0, 0);
    return fx_make(a.v - b.v, a.scale);
}

fx_t fx_mul(fx_t a, fx_t b) {
    int64_t prod = a.v * b.v;
    int scale = a.scale + b.scale;
    return fx_make(prod, scale);
}

fx_t fx_div(fx_t a, fx_t b) {
    if (b.v == 0) return fx_make(0, 0);
    int target_scale = a.scale;
    int64_t num = a.v;
    int64_t den = b.v;
    int shift = target_scale - b.scale;
    if (shift > 0) {
        for (int i = 0; i < shift; i++) num *= 10;
    } else if (shift < 0) {
        for (int i = 0; i < -shift; i++) den *= 10;
    }
    return fx_make(num / den, target_scale);
}

bool fx_eq(fx_t a, fx_t b) {
    if (a.scale != b.scale) return false;
    return a.v == b.v;
}
