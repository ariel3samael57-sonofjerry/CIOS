#include <stdint.h>

    /* cios-model fallback: gemini,groq,openrouter,local */
    /* historical data only; paper/testnet */
/* paper kraken funding-rate impact sim */
int32_t simulate_funding_impact(int32_t returns, int32_t rate_bps, int32_t periods) {
    int32_t impact = (rate_bps * periods) / 10000;
    return returns - impact;
}
