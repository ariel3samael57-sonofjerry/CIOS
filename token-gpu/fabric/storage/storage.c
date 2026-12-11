#include <stdint.h>

int storage_init(void) { return 0; }
int storage_put(const uint8_t *data, size_t len, uint8_t addr[32]) { return 0; }
int storage_get(const uint8_t addr[32], uint8_t **data, size_t *len) { return 0; }
int storage_pin(const uint8_t addr[32]) { return 0; }
int storage_verify(const uint8_t addr[32]) { return 0; }
