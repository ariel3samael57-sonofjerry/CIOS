#include <stdint.h>
int main(void) {
    uint64_t bal = 1000, vested = 0;
    for (int i = 0; i < 4; i++) vested += bal / 4;
    return (vested == 1000) ? 0 : 1;
}
