#include <stdint.h>
static int run_loop(const uint8_t *bc, int len) {
    int pc = 0, acc = 0;
    while (pc < len) {
        uint8_t op = bc[pc++];
        if (op == 1) acc += bc[pc++];
        else if (op == 2) acc -= bc[pc++];
        else if (op == 0) break;
    }
    return acc;
}
int main(void) {
    uint8_t bc[] = {1,5,1,3,2,1,0};
    return run_loop(bc, 7) != 7;
}
