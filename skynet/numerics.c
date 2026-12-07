#include <stdint.h>

typedef int64_t fixed_t; /* Q32.32 */

enum engres_unit { ENGRES_NONE=0, ENGRES_MASS, ENGRES_LENGTH, ENGRES_TIME };

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (fixed_t)(((int64_t)a * b) >> 32); }

struct engres_val {
    fixed_t v;
    enum engres_unit u;
};
