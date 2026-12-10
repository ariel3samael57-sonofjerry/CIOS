#include <stdint.h>

/* paper-only walk-forward on ETH pairs; cios-model fallback gemini->groq->openrouter->local */
int32_t walkforward_optimize(uint64_t start, uint64_t end, uint32_t window) {
    (void)start; (void)end; (void)window;
    /* TODO: parameter sweep on paper data only; no mainnet, no keys */
    return 0;
}
