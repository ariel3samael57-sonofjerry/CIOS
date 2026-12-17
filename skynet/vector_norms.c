#include "fixedpoint.h"

fixed_t vec_norm2(fixed_t *v, int len) {
    fixed_t s = 0;
    for (int i = 0; i < len; i++) {
        fixed_t t = fixed_mul(v[i], v[i]);
        s = fixed_add(s, t);
    }
    return fixed_sqrt(s);
}
