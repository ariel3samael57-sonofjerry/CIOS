#include <stdint.h>

void generate_walkforward(uint64_t *buf, int len, int window) {
    for (int i = 0; i < len; i++) {
        buf[i] = (uint64_t)(i % window) * 100 + (i / window);
    }
}

int main(void) {
    uint64_t data[64];
    generate_walkforward(data, 64, 8);
    return data[0] == 0 ? 0 : 1;
}
