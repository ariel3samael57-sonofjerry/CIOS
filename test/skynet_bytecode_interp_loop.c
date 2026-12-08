#include <stdint.h>
#include <assert.h>

static int interp_loop(uint8_t *bc, size_t len) {
    size_t pc = 0;
    while (pc < len) {
        if (bc[pc] == 0) break;
        pc++;
    }
    return (int)pc;
}

int main(void) {
    uint8_t bc[] = {1,2,0,3};
    assert(interp_loop(bc, 4) == 2);
    return 0;
}
