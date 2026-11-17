#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    uint8_t data[32];
} Word;

typedef struct {
    uint8_t *data;
    size_t len;
} Bytes;

static void encode_uint256(const uint8_t *src, uint8_t *dst) {
    memset(dst, 0, 32);
    memcpy(dst + 12, src, 20);
}

static void decode_uint256(const uint8_t *src, uint8_t *dst) {
    memset(dst, 0, 20);
    memcpy(dst, src + 12, 20);
}

static void encode_bytes(const uint8_t *src, size_t len, uint8_t *dst, size_t *offset) {
    // Encode length
    uint8_t len_word[32];
    memset(len_word, 0, 32);
    // Simple length encoding for small values (fits in 8 bytes)
    for (size_t i = 0; i < 8; i++) {
        len_word[24 + i] = (len >> (56 - i * 8)) & 0xFF;
    }
    memcpy(dst + *offset, len_word, 32);
    *offset += 32;

    // Encode data padded to 32-byte boundary
    size_t padded_len = (len + 31) / 32 * 32;
    uint8_t data_word[32];
    for (size_t i = 0; i < padded_len; i += 32) {
        memset(data_word, 0, 32);
        size_t copy_len = (len - i < 32) ? (len - i) : 32;
        if (i < len) {
            memcpy(data_word, src + i, copy_len);
        }
        memcpy(dst + *offset, data_word, 32);
        *offset += 32;
    }
}

static int decode_bytes(const uint8_t *src, size_t src_len, uint8_t **dst, size_t *dst_len) {
    if (src_len < 32) return -1;

    // Decode length
    size_t len = 0;
    for (size_t i = 0; i < 8; i++) {
        len = (len << 8) | src[i + 24];
    }

    if (src_len < 32 + len) return -1;

    *dst = malloc(len);
    if (!*dst) return -1;
    memcpy(*dst, src + 32, len);
    *dst_len = len;
    return 0;
}

int abi_encode_uint256(const uint8_t *src, uint8_t *dst) {
    if (!src || !dst) return -1;
    encode_uint256(src, dst);
    return 0;
}

int abi_decode_uint256(const uint8_t *src, uint8_t *dst) {
    if (!src || !dst) return -1;
    decode_uint256(src, dst);
    return 0;
}

int abi_encode_bytes(const uint8_t *src, size_t len, uint8_t *dst, size_t *offset) {
    if (!src || !dst || !offset) return -1;
    encode_bytes(src, len, dst, offset);
    return 0;
}

int abi_decode_bytes(const uint8_t *src, size_t src_len, uint8_t **dst, size_t *dst_len) {
    if (!src || !dst || !dst_len) return -1;
    return decode_bytes(src, src_len, dst, dst_len);
}
