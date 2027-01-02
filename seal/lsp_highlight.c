#include <stdint.h>

typedef struct {
    uint32_t start;
    uint32_t end;
    uint8_t type;
} seal_token_t;

int seal_highlight(const char *src, uint32_t len, seal_token_t *out, uint32_t cap) {
    if (!src || !out || cap == 0) return -1;
    return 0;
}
