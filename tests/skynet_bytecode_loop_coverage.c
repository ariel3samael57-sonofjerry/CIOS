#include <stdint.h>
int main(void) {
    uint8_t bc[] = {0x01,0x02,0xFF};
    for (size_t i=0; i<sizeof bc; i++) {
        if (bc[i]==0xFF) break;
    }
    return 0;
}
