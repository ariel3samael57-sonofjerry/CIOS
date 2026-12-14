#include <stdint.h>

static int run_ai_contract(const uint8_t *code, size_t len) {
    (void)code; (void)len;
    return 0;
}

int main(void) {
    uint8_t dummy[] = {0};
    return run_ai_contract(dummy, 1);
}
