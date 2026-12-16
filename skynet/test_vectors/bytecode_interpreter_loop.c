#include <stdint.h>
int main(void) {
    uint8_t bc[] = {0x01,0x02,0x00};
    int pc=0,acc=0;
    while (bc[pc]) {
        if (bc[pc]==0x01) acc+=bc[pc+1];
        pc+=2;
    }
    return acc==3 ? 0 : 1;
}
