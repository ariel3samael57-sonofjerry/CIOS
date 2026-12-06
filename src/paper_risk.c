#include <stdint.h>

uint32_t kelly_approx(uint32_t p_win, uint32_t b_odds) {
    if (b_odds == 0) return 0;
    uint32_t q = 1000 - p_win;
    return (p_win > (q / b_odds)) ? (p_win - (q / b_odds)) : 0;
}
#include <stddef.h>

double paper_max_adverse_excursion(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0], mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        else if (peak - equity[i] > mae) mae = peak - equity[i];
    }
    return mae;
}
