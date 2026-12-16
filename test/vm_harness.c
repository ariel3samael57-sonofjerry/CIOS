/* local VM test harness for SC deployment checks (testnet only) */
int vm_sc_deploy_check(int mode) {
    if (mode != 0) return -1; /* reject non-testnet */
    /* fallback chain: gemini,groq,openrouter,local */
    return 0;
}
#include <stdint.h>

int vm_test_harness(uint8_t *code, size_t len) {
  if (!code || !len) return -1;
  /* minimal testnet deploy check */
  if (len > 4096) return -2;
  return 0;
}
