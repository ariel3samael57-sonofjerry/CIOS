/* Skynet stack VM (lang/skynet/vm.c).
 * Job #2613: made compilable and testable. It adds the missing <stdlib.h>,
 * passes an arg to every vm_emit call, resets code_size between self-tests,
 * makes arithmetic wrap mod 2^32 instead of signed-overflow UB, traps
 * INT32_MIN / -1, and lets tests build without main() via
 * -DSKY_VM_NO_MAIN. Loop vectors: tests/skynet-vm-loop-vectors.sh
 *
 * Job #3255 (repair of PR #2045 / queue #839): static bytecode verifier,
 * ported onto this vm.c. vm_verify() runs once before execution and does an
 * abstract interpretation over the control-flow graph, tracking only the
 * stack depth at each instruction. It rejects:
 *   VERIFY_BAD_OPCODE     unknown opcode
 *   VERIFY_BAD_JUMP       a JMP/JZ target outside [0, code_size)
 *   VERIFY_UNDERFLOW      an instruction pops more than the depth holds
 *   VERIFY_OVERFLOW       depth would exceed the VM's stack capacity
 *   VERIFY_DEPTH_MISMATCH two paths reach one instruction with different depths
 * Running past the last instruction is an implicit HALT (the #2613 loop
 * semantics), so it is not an error. vm_exec() refuses code that has not
 * been verified since its last vm_emit(). Division by zero and
 * INT32_MIN / -1 stay runtime faults. JMP/JZ make loops possible, so
 * vm->max_steps (0 = no bound) caps dispatches. Verifier tests:
 * tests/skynet-vm-verify.sh */
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>

typedef enum {
    OP_PUSH,
    OP_POP,
    OP_ADD,
    OP_SUB,
    OP_MUL,
    OP_DIV,
    OP_DUP,
    OP_SWAP,
    OP_HALT,
    OP_JMP,   /* ip = arg */
    OP_JZ,    /* pop v; if v == 0 then ip = arg */
    OP__COUNT
} OpCode;

typedef struct {
    OpCode op;
    int32_t arg;
} Instruction;

typedef enum {
    VERIFY_OK = 0,
    VERIFY_BAD_OPCODE,
    VERIFY_BAD_JUMP,
    VERIFY_UNDERFLOW,
    VERIFY_OVERFLOW,
    VERIFY_DEPTH_MISMATCH,
    VERIFY_NOMEM
} VerifyResult;

enum { VM_OK = 0, VM_ERR = -1, VM_ERR_UNVERIFIED = -3, VM_ERR_STEPS = -4 };

typedef struct {
    Instruction *code;
    size_t code_size;
    size_t code_cap;
    int32_t *stack;
    size_t stack_size;
    size_t stack_cap;
    size_t ip;
    int halted;
    int verified;        /* set by vm_verify(), cleared by vm_emit() */
    size_t max_depth;    /* deepest stack any path reaches (vm_verify) */
    size_t bad_ip;       /* instruction where verification failed */
    size_t max_steps;    /* dispatch bound for vm_exec(); 0 = none */
} VM;

/* Stack effect of each opcode: values it needs, values it leaves. */
static const struct { int pops; int pushes; } EFFECT[OP__COUNT] = {
    [OP_PUSH] = {0, 1}, [OP_POP] = {1, 0}, [OP_ADD] = {2, 1}, [OP_SUB] = {2, 1},
    [OP_MUL] = {2, 1},  [OP_DIV] = {2, 1}, [OP_DUP] = {1, 2}, [OP_SWAP] = {2, 2},
    [OP_HALT] = {0, 0}, [OP_JMP] = {0, 0}, [OP_JZ] = {1, 0},
};

static int vm_init(VM *vm, size_t code_cap, size_t stack_cap) {
    if (!vm) return -1;
    vm->code = (Instruction *)calloc(code_cap, sizeof(Instruction));
    vm->stack = (int32_t *)calloc(stack_cap, sizeof(int32_t));
    if (!vm->code || !vm->stack) {
        free(vm->code);
        free(vm->stack);
        return -1;
    }
    vm->code_cap = code_cap;
    vm->stack_cap = stack_cap;
    vm->code_size = 0;
    vm->stack_size = 0;
    vm->ip = 0;
    vm->halted = 0;
    vm->verified = 0;
    vm->max_depth = 0;
    vm->bad_ip = 0;
    vm->max_steps = 0;
    return 0;
}

static void vm_free(VM *vm) {
    if (!vm) return;
    free(vm->code);
    free(vm->stack);
    vm->code = NULL;
    vm->stack = NULL;
}

static int vm_push(VM *vm, int32_t val) {
    if (vm->stack_size >= vm->stack_cap) return -1;
    vm->stack[vm->stack_size++] = val;
    return 0;
}

static int vm_pop(VM *vm, int32_t *val) {
    if (vm->stack_size == 0) return -1;
    *val = vm->stack[--vm->stack_size];
    return 0;
}

static int vm_emit(VM *vm, OpCode op, int32_t arg) {
    if (vm->code_size >= vm->code_cap) return -1;
    vm->code[vm->code_size].op = op;
    vm->code[vm->code_size].arg = arg;
    vm->code_size++;
    vm->verified = 0; /* any edit needs a new verification */
    return 0;
}

/* Walk every reachable path once, recording the stack depth on entry to
 * each instruction. A program passes only if every path is stack-safe and
 * all paths agree on the depth wherever they join. */
static VerifyResult vm_verify(VM *vm) {
    size_t n = vm->code_size;
    vm->verified = 0;
    vm->max_depth = 0;
    vm->bad_ip = 0;
    if (n == 0) {                       /* nothing to run: trivially safe */
        vm->verified = 1;
        return VERIFY_OK;
    }
    long *depth = (long *)malloc(n * sizeof(long));    /* -1 = not reached */
    size_t *work = (size_t *)malloc(n * sizeof(size_t));
    if (!depth || !work) {
        free(depth);
        free(work);
        return VERIFY_NOMEM;
    }
    for (size_t i = 0; i < n; i++) depth[i] = -1;
    VerifyResult res = VERIFY_OK;
    size_t top = 0;
    depth[0] = 0;
    work[top++] = 0;
    /* Each instruction is queued at most once (only when first reached),
     * so the work list never holds more than n entries. */
#define FAIL(code, at) do { res = (code); vm->bad_ip = (at); goto done; } while (0)
#define REACH(target, d)                                   \
    do {                                                   \
        if (depth[(target)] < 0) {                         \
            depth[(target)] = (d);                         \
            work[top++] = (target);                        \
        } else if (depth[(target)] != (d)) {               \
            FAIL(VERIFY_DEPTH_MISMATCH, (target));         \
        }                                                  \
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
            REACH((size_t)in.arg, nd);
            if (in.op == OP_JMP) continue;
        }
        if (ip + 1 < n) REACH(ip + 1, nd);  /* else: implicit HALT at the end */
    }
#undef REACH
#undef FAIL
done:
    free(depth);
    free(work);
    if (res == VERIFY_OK) vm->verified = 1;
    return res;
}

/* Runs verified code. The stack checks below cannot fail after
 * vm_verify(); they stay as a second line of defence. */
static int vm_exec(VM *vm) {
    if (vm->halted) return VM_OK;       /* a halted VM waits for a reset */
    if (!vm->verified) return VM_ERR_UNVERIFIED;
    size_t steps = 0;
    while (!vm->halted && vm->ip < vm->code_size) {
        if (vm->max_steps && steps++ >= vm->max_steps) return VM_ERR_STEPS;
        Instruction instr = vm->code[vm->ip++];
        int32_t a, b;
        switch (instr.op) {
            case OP_PUSH:
                if (vm_push(vm, instr.arg) != 0) return -1;
                break;
            case OP_POP:
                if (vm_pop(vm, &a) != 0) return -1;
                break;
            case OP_ADD:
                if (vm_pop(vm, &b) != 0 || vm_pop(vm, &a) != 0) return -1;
                if (vm_push(vm, (int32_t)((uint32_t)a + (uint32_t)b)) != 0) return -1;
                break;
            case OP_SUB:
                if (vm_pop(vm, &b) != 0 || vm_pop(vm, &a) != 0) return -1;
                if (vm_push(vm, (int32_t)((uint32_t)a - (uint32_t)b)) != 0) return -1;
                break;
            case OP_MUL:
                if (vm_pop(vm, &b) != 0 || vm_pop(vm, &a) != 0) return -1;
                if (vm_push(vm, (int32_t)((uint32_t)a * (uint32_t)b)) != 0) return -1;
                break;
            case OP_DIV:
                if (vm_pop(vm, &b) != 0 || vm_pop(vm, &a) != 0) return -1;
                if (b == 0) return -1;
                if (a == INT32_MIN && b == -1) return -1; /* overflow */
                if (vm_push(vm, a / b) != 0) return -1;
                break;
            case OP_DUP:
                if (vm->stack_size == 0) return -1;
                if (vm_push(vm, vm->stack[vm->stack_size - 1]) != 0) return -1;
                break;
            case OP_SWAP:
                if (vm->stack_size < 2) return -1;
                a = vm->stack[vm->stack_size - 1];
                vm->stack[vm->stack_size - 1] = vm->stack[vm->stack_size - 2];
                vm->stack[vm->stack_size - 2] = a;
                break;
            case OP_HALT:
                vm->halted = 1;
                break;
            case OP_JMP:
                vm->ip = (size_t)instr.arg;
                break;
            case OP_JZ:
                if (vm_pop(vm, &a) != 0) return -1;
                if (a == 0) vm->ip = (size_t)instr.arg;
                break;
            default:
                return -1;
        }
    }
    return 0;
}

/* Clear the program and run state; keeps the buffers. */
static void vm_reset(VM *vm) {
    vm->stack_size = 0;
    vm->code_size = 0;
    vm->ip = 0;
    vm->halted = 0;
    vm->verified = 0;
}

#ifndef SKY_VM_NO_MAIN
/* Self-test: verify + run one program; 0 when stack/top match. */
static int run_prog(VM *vm, const Instruction *p, size_t n, size_t want_depth, int32_t want_top) {
    vm_reset(vm);
    for (size_t i = 0; i < n; i++) vm_emit(vm, p[i].op, p[i].arg);
    if (vm_verify(vm) != VERIFY_OK) return 1;
    if (vm_exec(vm) != 0) return 1;
    if (vm->stack_size != want_depth) return 1;
    if (want_depth && vm->stack[want_depth - 1] != want_top) return 1;
    return 0;
}

int main(void) {
    VM vm;
    if (vm_init(&vm, 64, 64) != 0) return 1;
    static const Instruction add[] = {{OP_PUSH, 2}, {OP_PUSH, 3}, {OP_ADD, 0}, {OP_HALT, 0}};
    static const Instruction sub[] = {{OP_PUSH, 10}, {OP_PUSH, 4}, {OP_SUB, 0}, {OP_HALT, 0}};
    static const Instruction mul[] = {{OP_PUSH, 3}, {OP_PUSH, 7}, {OP_MUL, 0}, {OP_HALT, 0}};
    static const Instruction dv[] = {{OP_PUSH, 8}, {OP_PUSH, 2}, {OP_DIV, 0}, {OP_HALT, 0}};
    static const Instruction dsw[] = {{OP_PUSH, 1}, {OP_PUSH, 2}, {OP_DUP, 0}, {OP_SWAP, 0}, {OP_HALT, 0}};
    int bad = 0;
    bad |= run_prog(&vm, add, 4, 1, 5);
    bad |= run_prog(&vm, sub, 4, 1, 6);
    bad |= run_prog(&vm, mul, 4, 1, 21);
    bad |= run_prog(&vm, dv, 4, 1, 4);
    bad |= run_prog(&vm, dsw, 5, 3, 2);
    if (!bad && (vm.stack[0] != 1 || vm.stack[1] != 2)) bad = 1;
    vm_free(&vm);
    return bad;
}
#endif /* SKY_VM_NO_MAIN */
