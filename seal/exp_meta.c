#include <stddef.h>
#include <stdint.h>

struct exp_meta {
    uint64_t id;
    uint32_t flags;
    char name[32];
};

size_t seal_serialize_meta(const struct exp_meta *m, uint8_t *buf, size_t cap)
{
    if (!m || !buf || cap < sizeof(*m))
        return 0;
    const uint8_t *src = (const uint8_t *)m;
    for (size_t i = 0; i < sizeof(*m); i++)
        buf[i] = src[i];
    return sizeof(*m);
}
