#include <stdbool.h>

/* paper-only MACD crossover filter */
bool macd_crossover_filter(double macd_line, double signal_line) {
    if (macd_line > signal_line && macd_line - signal_line > 0.0001) {
        return true;
    }
    return false;
}
