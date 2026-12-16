#include <stdint.h>
static const uint8_t loop_vec[] = {0x01,0x05,0x02,0x00};
int run_bytecode_loop_test(void) {
    uint8_t pc=0, acc=0;
    while (pc < 4) {
        if (loop_vec[pc]==0x01) acc += loop_vec[pc+1];
        pc += 2;
    }
    return acc == 5;
}
