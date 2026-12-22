enum {
	OP_ADD = 0x10,
static float
bc_cast_fp(uint64_t v)
{
	return (float)v;
}

	OP_SUB,
	OP_MUL,
	OP_DIV,
};

static int exec_arith(int op, int a, int b) {
	if (op == OP_ADD) return a + b;
	if (op == OP_SUB) return a - b;
	if (op == OP_MUL) return a * b;
	if (op == OP_DIV) return b ? a / b : 0;
	return 0;
}
#include <stdint.h>

int run_bytecode(uint8_t *bc, int len) {
    int stack[16];
    int sp = 0;
    for (int i = 0; i < len; ) {
        uint8_t op = bc[i++];
        if (op == 1) { stack[sp++] = bc[i++]; }
        else if (op == 2) { int b=stack[--sp]; int a=stack[--sp]; stack[sp++]=a+b; }
        else if (op == 3) { int b=stack[--sp]; int a=stack[--sp]; stack[sp++]=a-b; }
        else if (op == 0) break;
    }
    return sp ? stack[sp-1] : 0;
}
#include <stdint.h>

enum {
	OP_ADD = 0x10,
	OP_SUB,
	OP_MUL,
	OP_DIV
};

int64_t bc_exec(int64_t *stack, int sp, uint8_t op) {
	if (op == OP_ADD) return stack[sp-2] + stack[sp-1];
	if (op == OP_SUB) return stack[sp-2] - stack[sp-1];
	if (op == OP_MUL) return stack[sp-2] * stack[sp-1];
	if (op == OP_DIV && stack[sp-1] != 0) return stack[sp-2] / stack[sp-1];
	return 0;
}
#include <stdint.h>

void skynet_interp(uint8_t *bc) {
    for (;;) {
        uint8_t op = *bc++;
        if (op == 0) break;
        if (op == 1) { /* nop */ }
    }
}

void skynet_interp(const uint8_t *bc, uint32_t *regs) {
    for (;;) {
        uint8_t op = *bc++;
        if (op == 0) break;
        if (op == 1) { uint8_t r=*bc++; regs[r]++; }
        if (op == 2) { uint8_t r=*bc++; regs[r]--; }
        if (op == 3) break;
    }
}
static int interp_fcmp(uint8_t op, double a, double b) {
    switch (op) {
    case 0x50: return a < b;
    case 0x51: return a <= b;
    case 0x52: return a > b;
    case 0x53: return a >= b;
    case 0x54: return a == b;
    }
    return 0;
}

#include <stdint.h>
static int64_t regs[4];
void skynet_run(const uint8_t *bc, size_t n) {
  size_t ip = 0;
  while (ip < n) {
    uint8_t op = bc[ip++];
    if (op == 0x01) { uint8_t d=bc[ip++]; regs[d]+=regs[bc[ip++]]; }
    else if (op == 0x02) { uint8_t d=bc[ip++]; regs[d]-=regs[bc[ip++]]; }
    else if (op == 0x03) { uint8_t d=bc[ip++]; regs[d]*=regs[bc[ip++]]; }
    else if (op == 0x04) break;
  }
}
/* Minimal bytecode interpreter for Skynet v0.1 kernel bootstrapping.
 * This file implements a simple interpreter loop that can execute a
 * small set of opcodes. It is intended for testnet or paper use only.
 * No external dependencies beyond stdint.h. */

#include <stdint.h>
#include <stddef.h>

/* Define a minimal opcode set. */
typedef enum {
    OP_NOP   = 0x00, /* No operation */
    OP_HALT  = 0x01, /* Stop execution */
    OP_ADD   = 0x02, /* Add top two stack values */
    OP_SUB   = 0x03, /* Subtract top two stack values */
    OP_PUSH  = 0x04, /* Push immediate 32-bit value onto stack */
    OP_POP   = 0x05  /* Pop top of stack */
} opcode_t;

/* Simple stack implementation. */
struct stack {
    int32_t data[64];
    int top;
};

static void stack_init(struct stack *s) { s->top = -1; }
static int stack_push(struct stack *s, int32_t v) {
    if (s->top >= 63) return -1; /* stack overflow */
    s->data[++s->top] = v;
    return 0;
}
static int stack_pop(struct stack *s, int32_t *v) {
    if (s->top < 0) return -1; /* stack underflow */
    *v = s->data[s->top--];
    return 0;
}

/* Interpreter entry point. Returns 0 on success, negative on error. */
int run_bytecode(const uint8_t *code, size_t len) {
    struct stack s;
    stack_init(&s);
    size_t pc = 0;

    while (pc < len) {
        opcode_t op = (opcode_t)code[pc++];
        switch (op) {
            case OP_NOP:
                /* Do nothing */
                break;
            case OP_HALT:
                return 0;
            case OP_ADD: {
                int32_t a, b;
                if (stack_pop(&s, &b) < 0) return -1;
                if (stack_pop(&s, &a) < 0) return -1;
                stack_push(&s, a + b);
                break;
            }
            case OP_SUB: {
                int32_t a, b;
                if (stack_pop(&s, &b) < 0) return -1;
                if (stack_pop(&s, &a) < 0) return -1;
                stack_push(&s, a - b);
                break;
            }
            case OP_PUSH: {
                if (pc + 4 > len) return -1; /* not enough bytes */
                int32_t val = (int32_t)(code[pc] |
                                         (code[pc+1] << 8) |
                                         (code[pc+2] << 16) |
                                         (code[pc+3] << 24));
                pc += 4;
                stack_push(&s, val);
                break;
            }
            case OP_POP: {
                int32_t dummy;
                stack_pop(&s, &dummy);
                break;
            }
            default:
                /* Unknown opcode */
                return -1;
        }
    }
    return -1; /* No HALT encountered */
}

