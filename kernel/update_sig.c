#include "include/update_sig.h"
#include "include/evolve.h"
#include "monocypher-ed25519.h"

static uint32_t crc32_ieee(const uint8_t *data, uint32_t len) {
    uint32_t crc = 0xFFFFFFFFu;
    for (uint32_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int b = 0; b < 8; b++)
            crc = (crc >> 1) ^ (0xEDB88320u & (uint32_t)-(int)(crc & 1));
    }
    return ~crc;
}

int update_sig_verify(const void *pkg, uint32_t len, const uint8_t pub[UPDATE_PUB_LEN]) {
    if (!pkg || !pub)
        return -1;
    if (len < sizeof(struct aiup_header) + sizeof(struct update_trailer))
        return -1;

    const struct aiup_header *h = (const struct aiup_header *)pkg;
    if (h->magic != AIUP_MAGIC)
        return -1;

    uint64_t body = (uint64_t)sizeof(struct aiup_header) + (uint64_t)h->size;
    uint64_t total = body + sizeof(struct update_trailer);
    if (body < sizeof(struct aiup_header) || total != (uint64_t)len)
        return -1;

    const uint8_t *bytes = (const uint8_t *)pkg;
    const uint8_t *payload = bytes + sizeof(struct aiup_header);
    if (crc32_ieee(payload, h->size) != h->crc32)
        return -1;

    const struct update_trailer *tr =
        (const struct update_trailer *)(bytes + body);
    if (tr->magic != AISG_MAGIC || tr->alg != UPDATE_ALG_ED25519)
        return -1;

    if (crypto_ed25519_check(tr->sig, pub, bytes, (size_t)body) != 0)
        return -1;
    return 0;
}
