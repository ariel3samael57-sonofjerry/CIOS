#include <stdint.h>
static int test_ai_lang_numerics(void) {
    int64_t a = 0x1A2B3C4D5E6F;
    uint32_t b = 0b101010;
    double c = 1.23e-4;
    (void)a; (void)b; (void)c;
    return 0;
}
