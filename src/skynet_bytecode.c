#include <stdint.h>
int skynet_loop(uint8_t *bc, size_t len) {
    for (size_t i = 0; i < len; ) {
        uint8_t op = bc[i++];
        if (op == 0) break;
        if (op == 1 && i + 1 <= len) i += 1;
    }
    return 0;
}
int main(void) {
    uint8_t t[] = {1,0,0};
    return skynet_loop(t, 3);
}
