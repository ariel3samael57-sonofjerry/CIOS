#include <stdint.h>

typedef int32_t fixed_t;

fixed_t skynet_step(fixed_t state, fixed_t input, int dim) {
    if (dim < 0 || dim > 3) return 0;
    fixed_t next = state + (input >> dim);
    return next;
}
