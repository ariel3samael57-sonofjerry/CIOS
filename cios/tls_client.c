#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    uint8_t *buf;
    size_t len;
    size_t cap;
} tls_buf_t;

typedef struct {
    tls_buf_t rx;
    tls_buf_t tx;
    uint8_t session_id[32];
    uint8_t session_id_len;
    uint8_t cipher_suite[2];
    uint8_t key_block[64];
    uint8_t iv[16];
    int handshake_complete;
} tls_ctx_t;

static int tls_buf_append(tls_buf_t *b, const uint8_t *data, size_t len) {
    if (b->len + len > b->cap) return -1;
    memcpy(b->buf + b->len, data, len);
    b->len += len;
    return 0;
}

static int tls_send_record(tls_ctx_t *ctx, uint8_t type, const uint8_t *payload, size_t len) {
    uint8_t header[5];
    header[0] = 0x17; // Application Data
    header[1] = 0x03; // TLS 1.3
    header[2] = 0x03;
    header[3] = (len >> 8) & 0xFF;
    header[4] = len & 0xFF;
    
    if (tls_buf_append(&ctx->tx, header, 5) != 0) return -1;
    if (tls_buf_append(&ctx->tx, payload, len) != 0) return -1;
    return 0;
}

static int tls_parse_client_hello(tls_ctx_t *ctx, const char *host, size_t host_len) {
    uint8_t hello[256];
    size_t pos = 0;
    
    // Handshake Type: ClientHello (1)
    hello[pos++] = 0x01;
    // Length (3 bytes)
    size_t body_len = 0;
    // Version
    hello[pos++] = 0x03;
    hello[pos++] = 0x03;
    // Random (32 bytes)
    for (int i = 0; i < 32; i++) hello[pos++] = 0x00;
    // Session ID
    hello[pos++] = 0x00;
    // Cipher Suites (2 bytes length + suites)
    hello[pos++] = 0x00;
    hello[pos++] = 0x04;
    hello[pos++] = 0x13; // TLS_AES_128_GCM_SHA256
    hello[pos++] = 0x01;
    hello[pos++] = 0x13; // TLS_AES_256_GCM_SHA384
    hello[pos++] = 0x02;
    // Compression Methods
    hello[pos++] = 0x01;
    hello[pos++] = 0x00;
    // Extensions
    size_t ext_start = pos;
    hello[pos++] = 0x00;
    hello[pos++] = 0x00;
    
    // SNI Extension
    hello[pos++] = 0x00; // SNI Type
    hello[pos++] = 0x00;
    hello[pos++] = (host_len + 3) >> 8;
    hello[pos++] = (host_len + 3) & 0xFF;
    hello[pos++] = 0x00; // Host Name Type
    hello[pos++] = host_len >> 8;
    hello[pos++] = host_len & 0xFF;
    memcpy(&hello[pos], host, host_len);
    pos += host_len;
    
    // Update Extension Length
    size_t ext_len = pos - ext_start - 2;
    hello[ext_start] = ext_len >> 8;
    hello[ext_start + 1] = ext_len & 0xFF;
    
    // Update Body Length
    body_len = pos - 4; // Exclude type and length fields
    hello[1] = (body_len >> 16) & 0xFF;
    hello[2] = (body_len >> 8) & 0xFF;
    hello[3] = body_len & 0xFF;
    
    // Record Layer Header
    uint8_t record[5];
    record[0] = 0x16; // Handshake
    record[1] = 0x03;
    record[2] = 0x03;
    record[3] = pos >> 8;
    record[4] = pos & 0xFF;
    
    if (tls_buf_append(&ctx->tx, record, 5) != 0) return -1;
    if (tls_buf_append(&ctx->tx, hello, pos) != 0) return -1;
    return 0;
}

int tls_client_init(tls_ctx_t *ctx, uint8_t *rx_buf, size_t rx_cap, uint8_t *tx_buf, size_t tx_cap) {
    memset(ctx, 0, sizeof(tls_ctx_t));
    ctx->rx.buf = rx_buf;
    ctx->rx.cap = rx_cap;
    ctx->tx.buf = tx_buf;
    ctx->tx.cap = tx_cap;
    return 0;
}

int tls_client_start_handshake(tls_ctx_t *ctx, const char *host) {
    if (!ctx->handshake_complete) {
        if (tls_parse_client_hello(ctx, host, strlen(host)) != 0) return -1;
    }
    return 0;
}

int tls_client_send_http_get(tls_ctx_t *ctx, const char *path) {
    char request[256];
    int len = 0;
    const char *prefix = "GET ";
    len += (int)strlen(prefix);
    memcpy(request + len, prefix, strlen(prefix));
    len += (int)strlen(path);
    memcpy(request + len, path, strlen(path));
    len += (int)strlen(" HTTP/1.1\r\nHost: \r\n\r\n");
    // Note: In a real implementation, Host header would be populated
    // This is a prototype structure
    
    if (tls_send_record(ctx, 0x17, (uint8_t*)request, len) != 0) return -1;
    return 0;
}
