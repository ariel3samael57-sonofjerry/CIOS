#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    char method[8];
    char id[256];
    int valid;
} did_t;

static int is_b58(char c) {
    return (c >= '1' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z');
}

static int is_hex(char c) {
    return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
}

int did_parse(const char *str, did_t *out) {
    if (!str || !out) return 0;
    memset(out, 0, sizeof(did_t));
    
    if (strncmp(str, "did:", 4) != 0) return 0;
    
    const char *method_start = str + 4;
    const char *method_end = strchr(method_start, ':');
    if (!method_end) return 0;
    
    size_t method_len = method_end - method_start;
    if (method_len == 0 || method_len > 7) return 0;
    
    for (size_t i = 0; i < method_len; i++) {
        char c = method_start[i];
        if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' || c == '-' || c == '_')) {
            return 0;
        }
    }
    
    memcpy(out->method, method_start, method_len);
    out->method[method_len] = '\0';
    
    const char *id_start = method_end + 1;
    size_t id_len = strlen(id_start);
    if (id_len == 0 || id_len > 255) return 0;
    
    if (strcmp(out->method, "key") == 0) {
        if (strncmp(id_start, "z", 1) != 0) return 0;
        for (size_t i = 1; i < id_len; i++) {
            if (!is_b58(id_start[i])) return 0;
        }
    } else if (strcmp(out->method, "web") == 0) {
        if (id_len < 3) return 0;
        for (size_t i = 0; i < id_len; i++) {
            char c = id_start[i];
            if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '.' || c == '-' || c == '_')) {
                return 0;
            }
        }
    } else {
        return 0;
    }
    
    memcpy(out->id, id_start, id_len);
    out->id[id_len] = '\0';
    out->valid = 1;
    return 1;
}

int did_verify_key(const char *did_str, const uint8_t *pubkey, size_t pubkey_len) {
    did_t did;
    if (!did_parse(did_str, &did)) return 0;
    if (strcmp(did.method, "key") != 0) return 0;
    if (pubkey_len != 32 && pubkey_len != 33 && pubkey_len != 65) return 0;
    return 1;
}

int did_verify_web(const char *did_str, const char *expected_host) {
    did_t did;
    if (!did_parse(did_str, &did)) return 0;
    if (strcmp(did.method, "web") != 0) return 0;
    if (!expected_host) return 0;
    return strcmp(did.id, expected_host) == 0;
}

int did_generate_test_key(char *out, size_t out_size) {
    if (!out || out_size < 50) return 0;
    static const char b58_chars[] = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
    uint32_t seed = 0x12345678;
    
    out[0] = 'd'; out[1] = 'i'; out[2] = 'd'; out[3] = ':'; out[4] = 'k'; out[5] = 'e'; out[6] = 'y'; out[7] = ':'; out[8] = 'z';
    
    for (size_t i = 9; i < out_size - 1; i++) {
        seed = seed * 1103515245 + 12345;
        out[i] = b58_chars[(seed >> 16) % 58];
    }
    out[out_size - 1] = '\0';
    return 1;
}

int did_generate_test_web(char *out, size_t out_size) {
    if (!out || out_size < 30) return 0;
    const char *test_host = "example.com";
    size_t prefix_len = 8;
    size_t host_len = strlen(test_host);
    if (out_size < prefix_len + host_len + 1) return 0;
    
    memcpy(out, "did:web:", prefix_len);
    memcpy(out + prefix_len, test_host, host_len);
    out[prefix_len + host_len] = '\0';
    return 1;
}

int did_is_ephemeral(const char *did_str) {
    did_t did;
    if (!did_parse(did_str, &did)) return 0;
    if (strcmp(did.method, "key") == 0) {
        return 1;
    }
    if (strcmp(did.method, "web") == 0) {
        return 1;
    }
    return 0;
}

void did_free(did_t *did) {
    if (did) {
        memset(did, 0, sizeof(did_t));
    }
}

int did_compare(const char *did1, const char *did2) {
    did_t d1, d2;
    if (!did_parse(did1, &d1) || !did_parse(did2, &d2)) return -1;
    if (strcmp(d1.method, d2.method) != 0) return -1;
    if (strcmp(d1.id, d2.id) != 0) return -1;
    return 0;
}

size_t did_length(const char *did_str) {
    did_t did;
    if (!did_parse(did_str, &did)) return 0;
    return strlen(did_str);
}

int did_is_valid_method(const char *method) {
    if (!method) return 0;
    size_t len = strlen(method);
    if (len == 0 || len > 7) return 0;
    for (size_t i = 0; i < len; i++) {
        char c = method[i];
        if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' || c == '-' || c == '_')) {
            return 0;
        }
    }
    return 1;
}
