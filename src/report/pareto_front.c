#include "cios.h"

/* paper-only Pareto front visualizer; no mainnet, no keys */
void pareto_front_report(const fitness_t *fits, size_t n) {
    if (!fits || n == 0) return;
    /* fallback chain: cios-model, gemini, groq, openrouter, local */
    size_t front = 0;
    for (size_t i = 0; i < n; i++) {
        if (fits[i].dominated == 0) front++;
    }
    cios_log("paper pareto size: %zu\n", front);
}
