#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double open;
    double high;
    double low;
    double close;
} Bar;

typedef struct {
    int64_t start;
    int64_t end;
    double score;
} FoldResult;

static bool is_breakout(const Bar *bars, int64_t i, int64_t lookback) {
    if (i < lookback) return false;
    double max_high = bars[i - 1].high;
    for (int64_t j = i - 2; j >= i - lookback; --j) {
        if (bars[j].high > max_high) max_high = bars[j].high;
    }
    return bars[i].close > max_high;
}

static double evaluate_fold(const Bar *bars, int64_t start, int64_t end, int64_t lookback) {
    int64_t hits = 0;
    int64_t total = 0;
    for (int64_t i = start; i < end; ++i) {
        if (i < lookback) continue;
        total++;
        if (is_breakout(bars, i, lookback)) {
            hits++;
        }
    }
    if (total == 0) return 0.0;
    return (double)hits / (double)total;
}

FoldResult walk_forward_validate(const Bar *bars, int64_t n, int64_t train_len, int64_t test_len, int64_t lookback) {
    FoldResult res = {0, 0, 0.0};
    if (n < train_len + test_len || train_len <= 0 || test_len <= 0) return res;
    int64_t start = train_len;
    int64_t end = train_len + test_len;
    res.start = start;
    res.end = end;
    res.score = evaluate_fold(bars, start, end, lookback);
    return res;
}
