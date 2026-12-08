#include <stdint.h>

struct metrics {
int precision(int tp, int fp) { return tp + fp ? 100 * tp / (tp + fp) : 0; }
int recall(int tp, int fn) { return tp + fn ? 100 * tp / (tp + fn) : 0; }
int false_pos_budget(int fp, int total) { return total ? 100 * fp / total : 0; }
    double precision;
    double recall;
    double fp_budget;
};

struct metrics forex_bot_eval(uint32_t tp, uint32_t fp, uint32_t fn, uint32_t tn) {
    struct metrics m = {0};
    m.precision = (tp + fp) ? (double)tp / (tp + fp) : 0;
    m.recall = (tp + fn) ? (double)tp / (tp + fn) : 0;
    m.fp_budget = (double)fp / (tn + fp);
    return m;
}
