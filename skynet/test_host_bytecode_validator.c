#include <assert.h>
#include <stdint.h>

int host_bytecode_validate(const uint8_t *bc, size_t len);

int main(void) {
    uint8_t good[] = {0x01, 0x00};
    uint8_t bad[] = {0xFF};
    assert(host_bytecode_validate(good, 2) == 0);
    assert(host_bytecode_validate(bad, 1) != 0);
    assert(host_bytecode_validate(NULL, 0) != 0);
    return 0;
}
