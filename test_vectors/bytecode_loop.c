#include <stdint.h>
int main(void) {
    uint8_t code[] = {0x01,0x02,0xFF};
    int pc=0, loops=0;
    while (pc < 3) {
        if (code[pc] == 0xFF) break;
        pc++; loops++;
    }
    return loops == 2 ? 0 : 1;
}
