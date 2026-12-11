#include <stdint.h>

static inline float fp_add(float a, float b) { return a + b; }
static inline float fp_sub(float a, float b) { return a - b; }
static inline float fp_mul(float a, float b) { return a * b; }
static inline float fp_div(float a, float b) { return b != 0.0f ? a / b : 0.0f; }

int bc_fp_op(uint8_t op, float *stack, int sp) {
    if (sp < 2) return -1;
    float b = stack[--sp], a = stack[sp-1];
    stack[sp-1] = (op==0?fp_add:op==1?fp_sub:op==2?fp_mul:fp_div)(a,b);
    return sp;
}
