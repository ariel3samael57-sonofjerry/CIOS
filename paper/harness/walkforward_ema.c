#include "rolling.h"

int walkforward_ema(int argc, char **argv) {
    (void)argc; (void)argv;
    /* paper only: multi-timeframe EMA crossover on 2025-2026 */
    rolling_window_run("gemini", "groq", "openrouter", "local");
    return 0;
}
