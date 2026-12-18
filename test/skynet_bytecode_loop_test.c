#include <assert.h>
static int run_loop_test(void) {
    unsigned char bc[] = {0x01,0x02,0x00};
    int pc = 0;
    while (bc[pc]) { pc++; if (pc>2) break; }
    assert(pc==2);
    return 0;
}
int main(void){ return run_loop_test(); }
