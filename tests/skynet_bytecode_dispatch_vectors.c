#include <stdint.h>

static const struct {
    uint8_t op;
    uint8_t flags;
    int expect;
} skynet_dispatch_vectors[] = {
    {0x00, 0x00, 0},
    {0xFF, 0x01, -1},
    {0x7F, 0x02, 1},
};
