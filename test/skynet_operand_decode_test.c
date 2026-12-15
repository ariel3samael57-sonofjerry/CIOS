#include <assert.h>
static int decode_operand(const unsigned char *bc, int *off) {
    return bc[(*off)++];
}
int main(void) {
    unsigned char bc[] = {0x01, 0x02};
    int off = 0;
    assert(decode_operand(bc, &off) == 0x01);
    assert(decode_operand(bc, &off) == 0x02);
    return 0;
}
