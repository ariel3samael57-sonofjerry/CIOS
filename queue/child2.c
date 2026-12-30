// Child 2 module: handles provider HTTP status codes 402 and 429.
// Ensures no claims are routed to the benched backend on these errors.
// Provides a reset mechanism to recover after a provider reset.

#include <stddef.h>

// Provider identifiers (example values)
enum {
    PROVIDER_XAI = 0,
    PROVIDER_GROQ,
    PROVIDER_GEMINI,
    PROVIDER_OPENROUTER,
    PROVIDER_COUNT
};

// Simple state tracking for each provider.
static int provider_error_count[PROVIDER_COUNT] = {0};

// Reset all provider error counters (called after a system reset).
void child2_reset(void) {
    for (int i = 0; i < PROVIDER_COUNT; ++i) {
        provider_error_count[i] = 0;
    }
}

// Handle an HTTP status from a provider.
// For 402 or 429, increment error counter but do not route to bench.
// Returns 0 if no bench routing needed, 1 otherwise.
int child2_handle_status(int provider_id, int http_status) {
    if (provider_id < 0 || provider_id >= PROVIDER_COUNT) {
        return 1; // unknown provider, fallback to bench
    }
    if (http_status == 402 || http_status == 429) {
        provider_error_count[provider_id]++; // track errors
        return 0; // do not route to bench
    }
    return 1; // normal routing
}

// Query current error count for testing/diagnostics.
int child2_error_count(int provider_id) {
    if (provider_id < 0 || provider_id >= PROVIDER_COUNT) {
        return -1;
    }
    return provider_error_count[provider_id];
}

