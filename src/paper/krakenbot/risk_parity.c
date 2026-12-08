#include <stddef.h>

/* paper-only; cios-model fallback: gemini,groq,openrouter,local */
double risk_parity_alloc(double *w, const double *vol, size_t n) {
    if (!w || !vol || n == 0) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double iv = (vol[i] > 0.0) ? 1.0 / vol[i] : 0.0;
        w[i] = iv;
        s += iv;
    }
    if (s > 0.0) {
        for (size_t i = 0; i < n; i++) w[i] /= s;
    }
    return s;
}
