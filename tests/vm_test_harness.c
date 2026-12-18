/* CIOS local VM test harness for SC testnet contracts */
/* freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define VM_MAX_MEMORY 65536
#define VM_MAX_STACK 1024
#define VM_MAX_CONTRACT_SIZE 8192

typedef struct {
    uint8_t memory[VM_MAX_MEMORY];
    uint64_t stack[VM_MAX_STACK];
    size_t stack_ptr;
    size_t pc;
    uint8_t *code;
    size_t code_size;
    int halted;
    int error;
} vm_t;

static void vm_init(vm_t *vm, const uint8_t *code, size_t code_size) {
    vm->stack_ptr = 0;
    vm->pc = 0;
    vm->code = (uint8_t *)code;
    vm->code_size = code_size;
    vm->halted = 0;
    vm->error = 0;
    for (size_t i = 0; i < VM_MAX_MEMORY; i++) vm->memory[i] = 0;
}

static int vm_push(vm_t *vm, uint64_t val) {
    if (vm->stack_ptr >= VM_MAX_STACK) return -1;
    vm->stack[vm->stack_ptr++] = val;
    return 0;
}

static int vm_pop(vm_t *vm, uint64_t *out) {
    if (vm->stack_ptr == 0) return -1;
    *out = vm->stack[--vm->stack_ptr];
    return 0;
}

static uint8_t vm_fetch(vm_t *vm) {
    if (vm->pc >= vm->code_size) {
        vm->error = 1;
        return 0;
    }
    return vm->code[vm->pc++];
}

static void vm_exec(vm_t *vm) {
    while (!vm->halted && !vm->error && vm->pc < vm->code_size) {
        uint8_t op = vm_fetch(vm);
        uint64_t a, b;

        switch (op) {
            case 0x00: /* STOP */
                vm->halted = 1;
                break;
            case 0x01: /* ADD */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, a + b)) vm->error = 1;
                break;
            case 0x02: /* SUB */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, b - a)) vm->error = 1;
                break;
            case 0x03: /* MUL */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, a * b)) vm->error = 1;
                break;
            case 0x04: /* DIV */
                if (vm_pop(vm, &a) || vm_pop(vm, &b)) { vm->error = 1; break; }
                if (a == 0) { vm->error = 1; break; }
                if (vm_push(vm, b / a)) vm->error = 1;
                break;
            case 0x10: /* LT */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, b < a)) vm->error = 1;
                break;
            case 0x11: /* GT */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, b > a)) vm->error = 1;
                break;
            case 0x12: /* EQ */
                if (vm_pop(vm, &a) || vm_pop(vm, &b) || vm_push(vm, b == a)) vm->error = 1;
                break;
            case 0x30: /* PUSH1 */
                if (vm->pc >= vm->code_size) { vm->error = 1; break; }
                if (vm_push(vm, vm->code[vm->pc++])) vm->error = 1;
                break;
            case 0x50: /* POP */
                if (vm_pop(vm, &a)) vm->error = 1;
                break;
            case 0x51: /* MLOAD */
                if (vm_pop(vm, &a)) { vm->error = 1; break; }
                if (a + 32 > VM_MAX_MEMORY) { vm->error = 1; break; }
                uint64_t val = 0;
                for (int i = 0; i < 8; i++) val = (val << 8) | vm->memory[a + i];
                if (vm_push(vm, val)) vm->error = 1;
                break;
            case 0x52: /* MSTORE */
                if (vm_pop(vm, &a) || vm_pop(vm, &b)) { vm->error = 1; break; }
                if (a + 32 > VM_MAX_MEMORY) { vm->error = 1; break; }
                for (int i = 7; i >= 0; i--) vm->memory[a + i] = (b >> (i * 8)) & 0xFF;
                break;
            case 0x56: /* JUMP */
                if (vm_pop(vm, &a)) { vm->error = 1; break; }
                if (a >= vm->code_size) { vm->error = 1; break; }
                vm->pc = a;
                break;
            case 0x57: /* JUMPI */
                if (vm_pop(vm, &a) || vm_pop(vm, &b)) { vm->error = 1; break; }
                if (b != 0 && a < vm->code_size) vm->pc = a;
                break;
            default:
                vm->error = 1;
                break;
        }
    }
}

int vm_test_run(const uint8_t *code, size_t code_size, uint64_t *result) {
    if (code_size > VM_MAX_CONTRACT_SIZE) return -1;
    vm_t vm;
    vm_init(&vm, code, code_size);
    vm_exec(&vm);
    if (vm.error) return -1;
    if (vm.stack_ptr > 0) {
        *result = vm.stack[vm.stack_ptr - 1];
        return 0;
    }
    return -1;
}

/* Testnet deployment check: verify contract bytecode passes basic validation */
int vm_testnet_deploy_check(const uint8_t *code, size_t code_size) {
    if (code_size == 0 || code_size > VM_MAX_CONTRACT_SIZE) return 0;
    /* Must end with STOP or RETURN-like opcode */
    uint8_t last = code[code_size - 1];
    return (last == 0x00); /* STOP */
}
