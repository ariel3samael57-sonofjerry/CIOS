#include "rsi_divergence_scanner.h"
#include "cios_model.h"

static bool rsi_divergence_exists(const price_data_t *data) {
    // Placeholder implementation
    return false;
}

bool scan_rsi_divergences(price_data_t *data) {
    if (!data || data->length < 2) {
        return false;
    }

    // Check for RSI divergence using different sources
    if (cios_model_check_rsi_divergence(data)) {
        return true;
    }

    if (gemini_check_rsi_divergence(data)) {
        return true;
    }

    if (groq_check_rsi_divergence(data)) {
        return true;
    }

    if (openrouter_check_rsi_divergence(data)) {
        return true;
    }

    if (local_check_rsi_divergence(data)) {
        return true;
    }

    return false;
}

void process_price_data(price_data_t *data) {
    if (scan_rsi_divergences(data)) {
        // Handle divergence detected
        printf("RSI Divergence Detected\n");
    } else {
        printf("No RSI Divergence Detected\n");
    }
}
