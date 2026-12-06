/*
 * Skynet bytecode VM with a static verifier (job #839).
 *
 * The verifier checks a program once, before it runs, so that vm_exec()
 * can never underflow or overflow the stack or jump outside the code.
 *
 * vm_verify() does an abstract interpretation over the control-flow graph.
 * It tracks only the stack depth at each instruction and rejects:
 *   VERIFY_BAD_OPCODE     unknown opcode
 *   VERIFY_BAD_JUMP       a JMP/JZ target outside [0, code_size)
 *   VERIFY_UNDERFLOW      an instruction pops more than the depth holds
 *   VERIFY_OVERFLOW       depth would exceed the VM's stack capacity
 *   VERIFY_DEPTH_MISMATCH two paths reach one instruction with different depths
 *   VERIFY_FALLS_OFF      a path runs past the last instruction without HALT
 *   VERIFY_EMPTY          no instructions
 * Programs with these errors are rejected; vm_exec() refuses unverified code.
 * Division by zero is a runtime error (VM_ERR_DIV0), not a verifier error.
 *
 * Build and self-test: cc -std=c11 -Wall -Wextra -Werror -o vm lang/skynet/vm.c && ./vm
 */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum {
    OP_PUSH,  /* push arg */
    OP_POP,
    OP_ADD,
    OP_SUB,
    OP_MUL,
    OP_DIV,
    OP_DUP,
    OP_SWAP,
    OP_JMP,   /* ip = arg */
    OP_JZ,    /* pop v; if v == 0 then ip = arg */
    OP_HALT,
    OP__COUNT
} OpCode;

typedef struct {
    OpCode op;
    int32_t arg;
} Instruction;

typedef enum {
    VERIFY_OK = 0,
    VERIFY_EMPTY,
    VERIFY_BAD_OPCODE,
    VERIFY_BAD_JUMP,
    VERIFY_UNDERFLOW,
    VERIFY_OVERFLOW,
    VERIFY_DEPTH_MISMATCH,
    VERIFY_FALLS_OFF
} VerifyResult;

enum { VM_OK = 0, VM_ERR = -1, VM_ERR_DIV0 = -2, VM_ERR_UNVERIFIED = -3, VM_ERR_STEPS = -4 };

typedef struct {
    Instruction *code;
    size_t code_size;
    size_t code_cap;
    int32_t *stack;
    size_t stack_size;
    size_t stack_cap;
    size_t ip;
    int halted;
    int verified;
    size_t max_depth; /* filled by vm_verify */
    size_t bad_ip;    /* instruction where verification failed */
} VM;

/* Stack effect of each opcode: how many values it needs, net change. */
static const struct { int pops; int pushes; } EFFECT[OP__COUNT] = {
    [OP_PUSH] = {0, 1}, [OP_POP] = {1, 0},  [OP_ADD] = {2, 1}, [OP_SUB] = {2, 1},
    [OP_MUL] = {2, 1},  [OP_DIV] = {2, 1},  [OP_DUP] = {1, 2}, [OP_SWAP] = {2, 2},
    [OP_JMP] = {0, 0},  [OP_JZ] = {1, 0},   [OP_HALT] = {0, 0},
};

static int vm_init(VM *vm, size_t code_cap, size_t stack_cap) {
    if (!vm || code_cap == 0 || stack_cap == 0) return VM_ERR;
    memset(vm, 0, sizeof(*vm));
    vm->code = calloc(code_cap, sizeof(Instruction));
    vm->stack = calloc(stack_cap, sizeof(int32_t));
    if (!vm->code || !vm->stack) {
        free(vm->code);
        free(vm->stack);
        return VM_ERR;
    }
    vm->code_cap = code_cap;
    vm->stack_cap = stack_cap;
    return VM_OK;
}

static void vm_free(VM *vm) {
    if (!vm) return;
    free(vm->code);
    free(vm->stack);
    vm->code = NULL;
    vm->stack = NULL;
}

static int vm_emit(VM *vm, OpCode op, int32_t arg) {
    if (vm->code_size >= vm->code_cap) return VM_ERR;
    vm->code[vm->code_size].op = op;
    vm->code[vm->code_size].arg = arg;
    vm->code_size++;
    vm->verified = 0; /* any change needs a new verification */
    return VM_OK;
}

static VerifyResult vm_verify(VM *vm) {
    size_t n = vm->code_size;
    vm->verified = 0;
    vm->max_depth = 0;
    vm->bad_ip = 0;
    if (n == 0) return VERIFY_EMPTY;
    long *depth = malloc(n * sizeof(long));   /* -1 = not reached yet */
    size_t *work = malloc(n * sizeof(size_t));
    if (!depth || !work) {
        free(depth);
        free(work);
        return VERIFY_OVERFLOW;
    }
    for (size_t i = 0; i < n; i++) depth[i] = -1;
    size_t top = 0;
    VerifyResult res = VERIFY_OK;
    depth[0] = 0;
    work[top++] = 0;

#define FAIL(code, at) do { res = (code); vm->bad_ip = (at); goto done; } while (0)
#define REACH(target, d, from)                                        \
    do {                                                              \
        if (depth[(target)] < 0) {                                    \
            depth[(target)] = (d);                                    \
            work[top++] = (target);                                   \
        } else if (depth[(target)] != (d)) {                          \
            FAIL(VERIFY_DEPTH_MISMATCH, (target));                    \
        }                                                             \
    } while (0)

    while (top > 0) {
        size_t ip = work[--top];
        Instruction in = vm->code[ip];
        if ((unsigned)in.op >= OP__COUNT) FAIL(VERIFY_BAD_OPCODE, ip);
        long d = depth[ip];
        if (d < EFFECT[in.op].pops) FAIL(VERIFY_UNDERFLOW, ip);
        long nd = d - EFFECT[in.op].pops + EFFECT[in.op].pushes;
        if (nd > (long)vm->stack_cap) FAIL(VERIFY_OVERFLOW, ip);
        if ((size_t)nd > vm->max_depth) vm->max_depth = (size_t)nd;
        if (in.op == OP_HALT) continue;
        if (in.op == OP_JMP || in.op == OP_JZ) {
            if (in.arg < 0 || (size_t)in.arg >= n) FAIL(VERIFY_BAD_JUMP, ip);
            REACH((size_t)in.arg, nd, ip);
            if (in.op == OP_JMP) continue;
        }
        if (ip + 1 >= n) FAIL(VERIFY_FALLS_OFF, ip);
        REACH(ip + 1, nd, ip);
    }
#undef REACH
#undef FAIL
done:
    free(depth);
    free(work);
    if (res == VERIFY_OK) vm->verified = 1;
    return res;
}

static void vm_reset(VM *vm) {
    vm->stack_size = 0;
    vm->ip = 0;
    vm->halted = 0;
}

/* Runs verified code. max_steps bounds loops (0 = no bound). The checks on
 * the stack below can no longer fail after vm_verify(); they stay as a
 * second line of defence. */
static int vm_exec(VM *vm, size_t max_steps) {
    if (!vm->verified) return VM_ERR_UNVERIFIED;
    size_t steps = 0;
    while (!vm->halted) {
        if (max_steps && steps++ >= max_steps) return VM_ERR_STEPS;
        if (vm->ip >= vm->code_size) return VM_ERR;
        Instruction in = vm->code[vm->ip++];
        int32_t a, b;
        size_t need = (size_t)EFFECT[in.op].pops;
        if (vm->stack_size < need) return VM_ERR;
        if (vm->stack_size - need + (size_t)EFFECT[in.op].pushes > vm->stack_cap) return VM_ERR;
        int32_t *s = vm->stack;
        size_t *sp = &vm->stack_size;
        switch (in.op) {
        case OP_PUSH: s[(*sp)++] = in.arg; break;
        case OP_POP: (*sp)--; break;
        case OP_ADD: b = s[--*sp]; a = s[--*sp]; s[(*sp)++] = (int32_t)((uint32_t)a + (uint32_t)b); break;
        case OP_SUB: b = s[--*sp]; a = s[--*sp]; s[(*sp)++] = (int32_t)((uint32_t)a - (uint32_t)b); break;
        case OP_MUL: b = s[--*sp]; a = s[--*sp]; s[(*sp)++] = (int32_t)((uint32_t)a * (uint32_t)b); break;
        case OP_DIV:
            b = s[--*sp]; a = s[--*sp];
            if (b == 0 || (a == INT32_MIN && b == -1)) return VM_ERR_DIV0;
            s[(*sp)++] = a / b;
            break;
        case OP_DUP: s[*sp] = s[*sp - 1]; (*sp)++; break;
        case OP_SWAP: a = s[*sp - 1]; s[*sp - 1] = s[*sp - 2]; s[*sp - 2] = a; break;
        case OP_JMP: vm->ip = (size_t)in.arg; break;
        case OP_JZ: a = s[--*sp]; if (a == 0) vm->ip = (size_t)in.arg; break;
        case OP_HALT: vm->halted = 1; break;
        default: return VM_ERR;
        }
    }
    return VM_OK;
}

/* ---------------------------------------------------------------- tests */

static int failures = 0;
#define CHECK(cond, name)                                     \
    do {                                                      \
        if (!(cond)) { printf("FAIL %s\n", name); failures++; } \
    } while (0)

typedef struct { OpCode op; int32_t arg; } Src;

static VerifyResult build(VM *vm, size_t stack_cap, const Src *p, size_t n) {
    vm_init(vm, n + 1, stack_cap); /* one spare slot for edit tests */
    for (size_t i = 0; i < n; i++) vm_emit(vm, p[i].op, p[i].arg);
    return vm_verify(vm);
}

#define N(a) (sizeof(a) / sizeof((a)[0]))

static void test_arith_and_stack_ops(void) {
    static const Src add[] = {{OP_PUSH, 2}, {OP_PUSH, 3}, {OP_ADD, 0}, {OP_HALT, 0}};
    static const Src div[] = {{OP_PUSH, 8}, {OP_PUSH, 2}, {OP_DIV, 0}, {OP_HALT, 0}};
    static const Src dsw[] = {{OP_PUSH, 1}, {OP_PUSH, 2}, {OP_DUP, 0}, {OP_SWAP, 0}, {OP_HALT, 0}};
    VM vm;
    CHECK(build(&vm, 8, add, N(add)) == VERIFY_OK && vm.max_depth == 2, "add verify");
    CHECK(vm_exec(&vm, 0) == VM_OK && vm.stack_size == 1 && vm.stack[0] == 5, "add exec");
    vm_free(&vm);
    CHECK(build(&vm, 8, div, N(div)) == VERIFY_OK && vm_exec(&vm, 0) == VM_OK && vm.stack[0] == 4, "div");
    vm_free(&vm);
    CHECK(build(&vm, 8, dsw, N(dsw)) == VERIFY_OK && vm_exec(&vm, 0) == VM_OK, "dup/swap exec");
    CHECK(vm.stack_size == 3 && vm.stack[0] == 1 && vm.stack[1] == 2 && vm.stack[2] == 2, "dup/swap result");
    vm_free(&vm);
}

static void test_loop_power_of_two(void) {
    /* x = 1; n = 5; while (n != 0) { x = x * 2; n = n - 1; }  -> 32 */
    static const Src p[] = {
        {OP_PUSH, 1},  /* 0          [x]        */
        {OP_PUSH, 5},  /* 1          [x n]      */
        {OP_DUP, 0},   /* 2  loop:   [x n n]    */
        {OP_JZ, 11},   /* 3  n==0 -> end [x n]  */
        {OP_SWAP, 0},  /* 4          [n x]      */
        {OP_PUSH, 2},  /* 5          [n x 2]    */
        {OP_MUL, 0},   /* 6          [n 2x]     */
        {OP_SWAP, 0},  /* 7          [2x n]     */
        {OP_PUSH, 1},  /* 8          [2x n 1]   */
        {OP_SUB, 0},   /* 9          [2x n-1]   */
        {OP_JMP, 2},   /* 10 -> loop            */
        {OP_POP, 0},   /* 11 end:    [x]        */
        {OP_HALT, 0},  /* 12                    */
    };
    VM vm;
    CHECK(build(&vm, 3, p, N(p)) == VERIFY_OK && vm.max_depth == 3, "loop verify");
    CHECK(vm_exec(&vm, 1000) == VM_OK && vm.stack_size == 1 && vm.stack[0] == 32, "loop exec");
    vm_free(&vm);
    /* The same loop needs depth 3: a 2-slot stack is rejected statically. */
    CHECK(build(&vm, 2, p, N(p)) == VERIFY_OVERFLOW, "loop needs depth 3");
    vm_free(&vm);
}

static void test_rejections(void) {
    static const Src underflow[] = {{OP_PUSH, 1}, {OP_ADD, 0}, {OP_HALT, 0}};
    static const Src overflow[] = {{OP_PUSH, 1}, {OP_PUSH, 2}, {OP_PUSH, 3}, {OP_HALT, 0}};
    static const Src badjump[] = {{OP_JMP, 7}, {OP_HALT, 0}};
    static const Src negjump[] = {{OP_PUSH, 0}, {OP_JZ, -1}, {OP_HALT, 0}};
    static const Src falls[] = {{OP_PUSH, 1}, {OP_POP, 0}};
    static const Src mismatch[] = {{OP_PUSH, 0}, {OP_JZ, 3}, {OP_PUSH, 9}, {OP_HALT, 0}};
    static const Src loopgrow[] = {{OP_PUSH, 1}, {OP_JMP, 0}};
    static const Src badop[] = {{(OpCode)99, 0}, {OP_HALT, 0}};
    VM vm;
    CHECK(build(&vm, 8, underflow, N(underflow)) == VERIFY_UNDERFLOW && vm.bad_ip == 1, "underflow");
    CHECK(vm_exec(&vm, 0) == VM_ERR_UNVERIFIED, "refuse unverified");
    vm_free(&vm);
    CHECK(build(&vm, 2, overflow, N(overflow)) == VERIFY_OVERFLOW && vm.bad_ip == 2, "overflow");
    vm_free(&vm);
    CHECK(build(&vm, 8, badjump, N(badjump)) == VERIFY_BAD_JUMP, "jump past end");
    vm_free(&vm);
    CHECK(build(&vm, 8, negjump, N(negjump)) == VERIFY_BAD_JUMP, "negative jump");
    vm_free(&vm);
    CHECK(build(&vm, 8, falls, N(falls)) == VERIFY_FALLS_OFF, "falls off end");
    vm_free(&vm);
    CHECK(build(&vm, 8, mismatch, N(mismatch)) == VERIFY_DEPTH_MISMATCH && vm.bad_ip == 3, "depth mismatch");
    vm_free(&vm);
    CHECK(build(&vm, 8, loopgrow, N(loopgrow)) == VERIFY_DEPTH_MISMATCH, "growing loop");
    vm_free(&vm);
    CHECK(build(&vm, 8, badop, N(badop)) == VERIFY_BAD_OPCODE, "bad opcode");
    vm_free(&vm);
    CHECK(build(&vm, 8, NULL, 0) == VERIFY_EMPTY, "empty");
    vm_free(&vm);
}

static void test_runtime_errors_and_reverify(void) {
    static const Src div0[] = {{OP_PUSH, 1}, {OP_PUSH, 0}, {OP_DIV, 0}, {OP_HALT, 0}};
    static const Src spin[] = {{OP_JMP, 0}};
    static const Src ok[] = {{OP_PUSH, 1}, {OP_HALT, 0}};
    VM vm;
    CHECK(build(&vm, 4, div0, N(div0)) == VERIFY_OK && vm_exec(&vm, 0) == VM_ERR_DIV0, "div0 runtime");
    vm_free(&vm);
    CHECK(build(&vm, 4, spin, N(spin)) == VERIFY_OK && vm_exec(&vm, 50) == VM_ERR_STEPS, "step bound");
    vm_free(&vm);
    CHECK(build(&vm, 4, ok, N(ok)) == VERIFY_OK && vm.verified == 1, "ok verifies");
    vm_emit(&vm, OP_POP, 0); /* any edit invalidates the verification */
    vm_reset(&vm);
    CHECK(vm_exec(&vm, 0) == VM_ERR_UNVERIFIED, "edit needs re-verify");
    vm_free(&vm);
}

int main(void) {
    test_arith_and_stack_ops();
    test_loop_power_of_two();
    test_rejections();
    test_runtime_errors_and_reverify();
    if (failures) {
        printf("%d failure(s)\n", failures);
        return 1;
    }
    printf("skynet vm verifier: ok\n");
    return 0;
}
