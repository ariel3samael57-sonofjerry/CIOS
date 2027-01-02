#include <stdint.h>

typedef struct {
    uint16_t port;
    uint8_t  state;
} seal_tcp_ctx_t;

int seal_tcp_init(seal_tcp_ctx_t *ctx, uint16_t port) {
    if (!ctx) return -1;
    ctx->port = port;
    ctx->state = 0;
    return 0;
}

int seal_tcp_listen(seal_tcp_ctx_t *ctx) {
    return ctx ? 0 : -1;
}
