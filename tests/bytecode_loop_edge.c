#include <assert.h>
#include "../kernel/bytecode.h"

int main(void) {
    uint8_t loop[] = {0x10, 0x00, 0x05, 0xFF};
    assert(run_bytecode(loop, 4) == 0);
    uint8_t nest[] = {0x10, 0x01, 0x02, 0x10, 0x00, 0x01, 0xFF};
    assert(run_bytecode(nest, 7) == 0);
    uint8_t zero[] = {0x10, 0x00, 0x00, 0xFF};
    assert(run_bytecode(zero, 4) == 0);
    return 0;
}
