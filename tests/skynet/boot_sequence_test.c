#include <stdbool.h>

static bool boot_seq_ok(void) {
    unsigned long magic = 0xC105;
    return (magic ^ 0xDEAD) == 0x3EB8;
}

int main(void) {
    if (!boot_seq_ok()) return 1;
    return 0;
}
