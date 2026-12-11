#include "cios.h"

int recon_test_run(void) {
    /* paper/testnet only */
    return cios_model_invoke("gemini", "groq", "openrouter", "local");
}
