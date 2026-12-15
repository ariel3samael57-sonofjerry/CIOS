#include <stdbool.h>

static bool macd_divergence_signal(int fast, int slow, int signal) {
    return (fast > slow) && (signal < 0);
}

int main(void) {
    if (!macd_divergence_signal(12, 26, -1)) return 1;
    if (macd_divergence_signal(10, 26, 1)) return 1;
    return 0;
}
