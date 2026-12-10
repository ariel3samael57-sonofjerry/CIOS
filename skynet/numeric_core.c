#include <stdint.h>

typedef struct { int64_t v; uint32_t unit; } sk_scalar;

sk_scalar sk_mul_scalar(sk_scalar a, int64_t s) {
    sk_scalar r = {a.v * s, a.unit};
    return r;
}
