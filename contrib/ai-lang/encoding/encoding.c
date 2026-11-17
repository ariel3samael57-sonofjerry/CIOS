#include <stdint.h>
#include <stddef.h>
#include <string.h>

/* Hex encoding */

static const char hex_chars[] = "0123456789abcdef";

int ai_hex_encode(const uint8_t *data, size_t len, char *out, size_t out_size) {
    if (data == NULL || out == NULL) return -1;
    if (out_size < len * 2 + 1) return -1;
    for (size_t i = 0; i < len; i++) {
        out[i * 2] = hex_chars[(data[i] >> 4) & 0x0f];
        out[i * 2 + 1] = hex_chars[data[i] & 0x0f];
    }
    out[len * 2] = '\0';
    return 0;
}

int ai_hex_decode(const char *hex, size_t hex_len, uint8_t *out, size_t out_size) {
    if (hex == NULL || out == NULL) return -1;
    if (hex_len % 2 != 0) return -1;
    if (out_size < hex_len / 2) return -1;
    for (size_t i = 0; i < hex_len / 2; i++) {
        char hi = hex[i * 2];
        char lo = hex[i * 2 + 1];
        uint8_t h = 0, l = 0;
        if (hi >= '0' && hi <= '9') h = hi - '0';
        else if (hi >= 'a' && hi <= 'f') h = hi - 'a' + 10;
        else if (hi >= 'A' && hi <= 'F') h = hi - 'A' + 10;
        else return -1;
        if (lo >= '0' && lo <= '9') l = lo - '0';
        else if (lo >= 'a' && lo <= 'f') l = lo - 'a' + 10;
        else if (lo >= 'A' && lo <= 'F') l = lo - 'A' + 10;
        else return -1;
        out[i] = (h << 4) | l;
    }
    return 0;
}

/* RLP encoding */

int ai_rlp_encode(const uint8_t *data, size_t len, uint8_t *out, size_t out_size) {
    if (data == NULL || out == NULL) return -1;
    size_t needed;
    if (len == 1 && data[0] < 0x80) {
        needed = 1;
    } else if (len < 56) {
        needed = 1 + len;
    } else {
        size_t len_len = 0;
        uint8_t tmp[8];
        uint8_t v = (uint8_t)len;
        while (v > 0) { tmp[len_len++] = v; v >>= 8; }
        needed = 1 + len_len + len;
    }
    if (out_size < needed) return -1;
    size_t pos = 0;
    if (len == 1 && data[0] < 0x80) {
        out[pos++] = data[0];
    } else if (len < 56) {
        out[pos++] = 0x80 + (uint8_t)len;
        memcpy(out + pos, data, len);
        pos += len;
    } else {
        size_t len_len = 0;
        uint8_t tmp[8];
        uint8_t v = (uint8_t)len;
        while (v > 0) { tmp[len_len++] = v; v >>= 8; }
        out[pos++] = 0xb7 + (uint8_t)len_len;
        for (size_t i = len_len; i > 0; i--) out[pos++] = tmp[i - 1];
        memcpy(out + pos, data, len);
        pos += len;
    }
    return 0;
}

/* Base58 encoding */

static const char b58_chars[] = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";

int ai_base58_encode(const uint8_t *data, size_t len, char *out, size_t out_size) {
    if (data == NULL || out == NULL) return -1;
    if (len == 0) { out[0] = '\0'; return 0; }
    size_t zeros = 0;
    while (zeros < len && data[zeros] == 0) zeros++;
    uint8_t buf[512];
    size_t buf_len = 0;
    for (size_t i = 0; i < len; i++) {
        uint32_t carry = data[i];
        for (size_t j = 0; j < buf_len; j++) {
            carry += (uint32_t)buf[j] * 256;
            buf[j] = (uint8_t)(carry % 58);
            carry /= 58;
        }
        while (carry > 0) {
            if (buf_len >= sizeof(buf)) return -1;
            buf[buf_len++] = (uint8_t)(carry % 58);
            carry /= 58;
        }
    }
    size_t total = zeros + buf_len;
    if (out_size < total + 1) return -1;
    for (size_t i = 0; i < zeros; i++) out[i] = '1';
    for (size_t i = 0; i < buf_len; i++) out[zeros + i] = b58_chars[buf[buf_len - 1 - i]];
    out[total] = '\0';
    return 0;
}

int ai_base58_decode(const char *b58, size_t b58_len, uint8_t *out, size_t out_size) {
    if (b58 == NULL || out == NULL) return -1;
    if (b58_len == 0) return 0;
    size_t zeros = 0;
    while (zeros < b58_len && b58[zeros] == '1') zeros++;
    uint8_t buf[512];
    size_t buf_len = 0;
    for (size_t i = 0; i < b58_len; i++) {
        uint32_t val = 0;
        const char *p = b58_chars;
        while (*p) {
            if (*p == b58[i]) break;
            p++;
            val++;
        }
        if (*p == '\0') return -1;
        uint32_t carry = val;
        for (size_t j = 0; j < buf_len; j++) {
            carry += (uint32_t)buf[j] * 58;
            buf[j] = (uint8_t)(carry % 256);
            carry /= 256;
        }
        while (carry > 0) {
            if (buf_len >= sizeof(buf)) return -1;
            buf[buf_len++] = (uint8_t)(carry % 256);
            carry /= 256;
        }
    }
    size_t total = zeros + buf_len;
    if (out_size < total) return -1;
    for (size_t i = 0; i < zeros; i++) out[i] = 0;
    for (size_t i = 0; i < buf_len; i++) out[zeros + i] = buf[buf_len - 1 - i];
    return 0;
}
