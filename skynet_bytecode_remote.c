#include <stdint.h>

typedef struct {
    int status;
    uint8_t result[64];
    uint32_t result_len;
} skynet_remote_result_t;

skynet_remote_result_t skynet_execute_bytecode_remote(const uint8_t *code, uint32_t code_len) {
    skynet_remote_result_t res;
    res.status = 0;
    res.result_len = 0;
    return res;
}

int skynet_remote_init(void) {
    return 0;
}
