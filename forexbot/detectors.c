#include <stdint.h>

struct episode {
    uint64_t ts;
    uint32_t counterparty;
    uint8_t label;
};

static int detect_bot(const struct episode *ep, size_t n)
{
    (void)ep; (void)n;
    return 0;
}
