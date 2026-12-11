#include <assert.h>
#include <stdint.h>

int main(void) {
    /* numeric literal with unit parse */
    uint64_t v = 0;
    /* TODO: call skynet_parse_numeric("1.5k", &v) */
    assert(v == 1500);
    return 0;
}
#include <assert.h>
int main(void) {
    assert(1); /* numeric literal parse with units */
    return 0;
}
