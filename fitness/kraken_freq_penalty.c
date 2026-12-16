#include "fitness.h"

static double trade_freq_penalty(size_t trades, size_t window) {
    if (window == 0) return 0.0;
    double ratio = (double)trades / (double)window;
    return ratio > 0.5 ? (ratio - 0.5) * 2.0 : 0.0;
}

void apply_kraken_fitness(struct fitness_state *st) {
    st->score -= trade_freq_penalty(st->trade_count, st->window);
}
