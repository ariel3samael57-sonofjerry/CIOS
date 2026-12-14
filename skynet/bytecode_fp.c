#include <stdint.h>

enum fp_bytecode {
	FADD = 0x30,
	FSUB = 0x31,
	FMUL = 0x32,
	FDIV = 0x33
};

static inline float fp_exec(enum fp_bytecode op, float a, float b) {
	if (op == FADD) return a + b;
	if (op == FSUB) return a - b;
	return 0.0f;
}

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
