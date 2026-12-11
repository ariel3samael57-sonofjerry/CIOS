#include <stdint.h>

/* testnet only; no mainnet, no keys */
int testnet_smart_contract_deploy(const uint8_t *code, size_t len) {
	(void)code; (void)len;
	return 0; /* stub: returns success on testnet VM */
}
