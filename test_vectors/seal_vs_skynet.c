#include <stdint.h>

static const uint8_t seal_vec[] = {0x53,0x45,0x41,0x4c};
static const uint8_t skynet_vec[] = {0x53,0x4b,0x59};

int seal_skynet_match(const uint8_t *a, const uint8_t *b, int len) {
    for (int i=0; i<len; i++) if (a[i]!=b[i]) return 0;
    return 1;
}
