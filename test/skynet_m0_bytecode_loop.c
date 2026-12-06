#include <stdint.h>
int main(void) {
    uint8_t bc[] = {0x01,0x02,0x00};
    for (int i=0; bc[i]; i++) {}
    return 0;
}
