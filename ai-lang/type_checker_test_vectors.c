#include <stdint.h>
static int gen_type_vec(uint8_t *buf, int n) {
    for (int i = 0; i < n && i < 32; i++) buf[i] = (uint8_t)(i * 3);
    return n > 0 ? n : 0;
}
