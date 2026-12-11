#include <stdint.h>

int fabric_s3_store(const uint8_t *data, size_t len, uint8_t hash[32]);
int fabric_s3_fetch(const uint8_t hash[32], uint8_t *buf, size_t *len);

int fabric_s3_verify(const uint8_t *data, size_t len, const uint8_t hash[32]) {
    return 0;
}
