#include <stdint.h>

static float fp_add(float a, float b) { return a + b; }
static float fp_sub(float a, float b) { return a - b; }
static float fp_mul(float a, float b) { return a * b; }
static float fp_div(float a, float b) { return b != 0.0f ? a / b : 0.0f; }

int skynet_bc_exec(uint8_t *bc, float *stack, int sp) {
    for (int i = 0; i < 16 && bc[i]; i++) {
        if (bc[i] == 0x20) stack[sp] = fp_add(stack[sp], stack[sp-1]);
        else if (bc[i] == 0x21) stack[sp] = fp_sub(stack[sp], stack[sp-1]);
        else if (bc[i] == 0x22) stack[sp] = fp_mul(stack[sp], stack[sp-1]);
        else if (bc[i] == 0x23) stack[sp] = fp_div(stack[sp], stack[sp-1]);
    }
    return sp;
}
#include <stdint.h>

enum {
	OP_ADD = 0x10,
	OP_MUL = 0x11,
};

static int64_t engres_add(int64_t a, int64_t b) { return a + b; }
static int64_t engres_mul(int64_t a, int64_t b) { return a * b; }

int interp_numeric(uint8_t op, int64_t *s) {
	if (op == OP_ADD) { s[0] = engres_add(s[0], s[1]); return 1; }
	if (op == OP_MUL) { s[0] = engres_mul(s[0], s[1]); return 1; }
	return 0;
}

void skynet_interp(uint8_t *bc, size_t n) {
    size_t ip = 0;
    while (ip < n) {
        uint8_t op = bc[ip++];
        if (op == 0x20) { /* vadd */
            /* vector op placeholder */
            ip += 2;
        } else if (op == 0x00) {
            break;
        }
    }
}
