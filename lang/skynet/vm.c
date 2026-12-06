/* Skynet stack VM (lang/skynet/vm.c).
 * Job #2613: made compilable and testable. It adds the missing <stdlib.h>,
 * passes an arg to every vm_emit call, resets code_size between self-tests,
 * makes arithmetic wrap mod 2^32 instead of signed-overflow UB, traps
 * INT32_MIN / -1, and lets tests build without main() via
 * -DSKY_VM_NO_MAIN. Loop vectors: tests/skynet-vm-loop-vectors.sh */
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
    OP_HALT
} OpCode;

typedef struct {
    OpCode op;
    int32_t arg;
} Instruction;

typedef struct {
    Instruction *code;
    size_t code_size;
    size_t code_cap;
    int32_t *stack;
    size_t stack_size;
    size_t stack_cap;
    size_t ip;
    int halted;
} VM;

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
    return 0;
}

static int vm_exec(VM *vm) {
    while (!vm->halted && vm->ip < vm->code_size) {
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
            default:
                return -1;
        }
    }
    return 0;
}

#ifndef SKY_VM_NO_MAIN
int main(void) {
    VM vm;
    if (vm_init(&vm, 64, 64) != 0) return 1;

    // Test 1: 2 + 3 = 5
    vm_emit(&vm, OP_PUSH, 2);
    vm_emit(&vm, OP_PUSH, 3);
    vm_emit(&vm, OP_ADD, 0);
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != 0) return 1;
    if (vm.stack_size != 1 || vm.stack[0] != 5) return 1;

    // Reset
    vm.stack_size = 0;
    vm.code_size = 0;
    vm.ip = 0;
    vm.halted = 0;

    // Test 2: 10 - 4 = 6
    vm_emit(&vm, OP_PUSH, 10);
    vm_emit(&vm, OP_PUSH, 4);
    vm_emit(&vm, OP_SUB, 0);
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != 0) return 1;
    if (vm.stack_size != 1 || vm.stack[0] != 6) return 1;

    // Reset
    vm.stack_size = 0;
    vm.code_size = 0;
    vm.ip = 0;
    vm.halted = 0;

    // Test 3: 3 * 7 = 21
    vm_emit(&vm, OP_PUSH, 3);
    vm_emit(&vm, OP_PUSH, 7);
    vm_emit(&vm, OP_MUL, 0);
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != 0) return 1;
    if (vm.stack_size != 1 || vm.stack[0] != 21) return 1;

    // Reset
    vm.stack_size = 0;
    vm.code_size = 0;
    vm.ip = 0;
    vm.halted = 0;

    // Test 4: 8 / 2 = 4
    vm_emit(&vm, OP_PUSH, 8);
    vm_emit(&vm, OP_PUSH, 2);
    vm_emit(&vm, OP_DIV, 0);
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != 0) return 1;
    if (vm.stack_size != 1 || vm.stack[0] != 4) return 1;

    // Reset
    vm.stack_size = 0;
    vm.code_size = 0;
    vm.ip = 0;
    vm.halted = 0;

    // Test 5: DUP and SWAP
    vm_emit(&vm, OP_PUSH, 1);
    vm_emit(&vm, OP_PUSH, 2);
    vm_emit(&vm, OP_DUP, 0);
    vm_emit(&vm, OP_SWAP, 0);
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != 0) return 1;
    if (vm.stack_size != 3 || vm.stack[0] != 1 ||
        vm.stack[1] != 2 || vm.stack[2] != 2) {
        vm_free(&vm);
        return 1;
    }

    vm_free(&vm);
    return 0;
}
#endif /* SKY_VM_NO_MAIN */
