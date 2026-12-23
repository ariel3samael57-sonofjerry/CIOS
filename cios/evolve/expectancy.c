#include <stdint.h>
#include <stddef.h>

typedef struct {
    double win_rate;
    double avg_win;
    double avg_loss;
    uint64_t trades;
} ExpectancyInput;

typedef struct {
    double score;
    int valid;
} ExpectancyResult;

ExpectancyResult cios_evolve_expectancy(const ExpectancyInput *in) {
    ExpectancyResult out = {0.0, 0};
    if (!in) return out;
    if (in->trades == 0) return out;
    if (in->win_rate < 0.0 || in->win_rate > 1.0) return out;
    if (in->avg_win < 0.0 || in->avg_loss < 0.0) return out;

    double p = in->win_rate;
    double w = in->avg_win;
    double l = in->avg_loss;

    double expectancy = (p * w) - ((1.0 - p) * l);

    if (expectancy < 0.0) {
        out.score = 0.0;
    } else {
        out.score = expectancy;
    }

    out.valid = 1;
    return out;
}

int cios_evolve_expectancy_is_better(const ExpectancyResult *a, const ExpectancyResult *b) {
    if (!a || !b) return 0;
    if (!a->valid && !b->valid) return 0;
    if (a->valid && !b->valid) return 1;
    if (!a->valid && b->valid) return 0;
    if (a->score > b->score) return 1;
    return 0;
}
