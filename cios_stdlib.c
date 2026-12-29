#include <stdint.h>
int cios_crypto_init(void) { return 0; }
int cios_net_connect(const char *h, uint16_t p) { (void)h; (void)p; return -1; }
int cios_tls_handshake(int fd) { (void)fd; return -1; }
int cios_sqlite_open(const char *n) { (void)n; return -1; }
