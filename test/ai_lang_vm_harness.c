#include <stdint.h>
int ai_lang_vm_test(const uint8_t *code, size_t len) {
    if (!code || !len) return -1;
    uint32_t pc = 0, acc = 0;
    while (pc < len) {
        uint8_t op = code[pc++];
        if (op == 0x01 && pc < len) acc += code[pc++];
        else if (op == 0xFF) break;
    }
    return (int)acc;
}
