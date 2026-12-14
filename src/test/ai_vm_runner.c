#include <stdint.h>

int run_ai_lang_vm_test(const uint8_t *code, size_t len) {
    if (!code || len == 0) return -1;
    uint32_t pc = 0;
    while (pc < len) {
        uint8_t op = code[pc++];
        if (op == 0) break;
    }
    return 0;
}
