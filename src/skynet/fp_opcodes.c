#include <stdint.h>

enum skynet_fp_op {
    FP_ADD = 0x30,
    FP_SUB = 0x31,
    FP_MUL = 0x32,
    FP_DIV = 0x33
};

static inline double skynet_fp_exec(enum skynet_fp_op op, double a, double b) {
    if (op == FP_ADD) return a + b;
    if (op == FP_SUB) return a - b;
    if (op == FP_MUL) return a * b;
    if (op == FP_DIV) return b != 0.0 ? a / b : 0.0;
    return 0.0;
}
