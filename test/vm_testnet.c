#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    uint8_t code[256];
    size_t len;
    uint64_t balance;
} VM;

static int vm_init(VM *vm, const uint8_t *code, size_t len) {
    if (!vm || !code || len == 0 || len > sizeof(vm->code)) return -1;
    memset(vm, 0, sizeof(*vm));
    memcpy(vm->code, code, len);
    vm->len = len;
    vm->balance = 1000000;
    return 0;
}

static int vm_exec(VM *vm, const char *fn) {
    if (!vm || !fn) return -1;
    if (strcmp(fn, "deploy") == 0) {
        if (vm->len < 4) return -1;
        vm->balance -= 100;
        return 0;
    }
    return -1;
}

int main(void) {
    VM vm;
    uint8_t code[] = {0x60, 0x00, 0x60, 0x00, 0x60, 0x00};
    
    if (vm_init(&vm, code, sizeof(code)) != 0) {
        fprintf(stderr, "init failed\n");
        return 1;
    }

    if (vm_exec(&vm, "deploy") != 0) {
        fprintf(stderr, "exec failed\n");
        return 1;
    }

    if (vm.balance != 999900) {
        fprintf(stderr, "balance mismatch\n");
        return 1;
    }

    return 0;
}
