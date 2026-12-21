#include <stdbool.h>
#include <stdint.h>

typedef struct {
    double price;
    double macd;
} macd_point_t;

typedef struct {
    bool bullish;
    bool bearish;
} macd_divergence_t;

macd_divergence_t detect_macd_divergence(const macd_point_t *series, size_t len) {
    macd_divergence_t result = {false, false};
    if (len < 2) return result;

    size_t i = len - 2;
    while (i > 0) {
        if (series[i].price > series[i-1].price && series[i].macd < series[i-1].macd) {
            result.bullish = true;
            break;
        }
        if (series[i].price < series[i-1].price && series[i].macd > series[i-1].macd) {
            result.bearish = true;
            break;
        }
        i--;
    }
    return result;
}

double macd_divergence_fitness(const macd_point_t *series, size_t len) {
    macd_divergence_t div = detect_macd_divergence(series, len);
    double score = 0.0;
    if (div.bullish) score += 1.0;
    if (div.bearish) score += 1.0;
    return score;
}
